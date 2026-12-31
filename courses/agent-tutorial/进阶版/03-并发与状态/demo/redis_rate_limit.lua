-- Distributed token bucket (reference demo; requires Redis 6+).
-- The point: check + decrement must be ONE atomic Lua script.
-- KEYS[1] = bucket key, e.g. "rl:{tenant-a}:rpm"
-- ARGV[1] = refill rate (tokens per second)
-- ARGV[2] = bucket capacity
-- ARGV[3] = cost of this request (default 1)
-- Returns {allowed, remaining_tokens, retry_after_seconds}
--
-- Production notes:
--   * Use Redis server TIME as the single clock source to avoid client clock skew.
--   * Hash tags in the key keep the same tenant on the same Redis Cluster slot.
--   * This is a rate limiter, not a billing ledger. Token accounting still needs
--     a durable database ledger with idempotent settlement.

local key = KEYS[1]
local rate = tonumber(ARGV[1])
local capacity = tonumber(ARGV[2])
local cost = tonumber(ARGV[3] or 1)

if rate == nil or capacity == nil or rate <= 0 or capacity <= 0 then
  return {0, "0", "invalid arguments"}
end

local now_parts = redis.call("TIME")
local now = tonumber(now_parts[1]) + tonumber(now_parts[2]) / 1000000

local data = redis.call("HMGET", key, "tokens", "ts")
local tokens = tonumber(data[1])
local ts = tonumber(data[2])

if tokens == nil then
  tokens = capacity
  ts = now
end

local elapsed = math.max(0, now - ts)
tokens = math.min(capacity, tokens + elapsed * rate)

local allowed = 0
local retry_after = 0
if tokens >= cost then
  tokens = tokens - cost
  allowed = 1
else
  retry_after = (cost - tokens) / rate
end

redis.call("HSET", key, "tokens", tokens, "ts", now)
local ttl_ms = math.ceil((capacity / rate) * 1000) + 1000
redis.call("PEXPIRE", key, ttl_ms)

return {allowed, tostring(tokens), tostring(retry_after)}
