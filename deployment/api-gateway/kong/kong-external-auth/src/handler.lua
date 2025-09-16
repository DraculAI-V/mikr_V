local http = require "resty.http"
local cjson = require "cjson.safe"
local kong = kong

local plugin = {
  PRIORITY = 900,
  VERSION = "0.1"
}

function plugin:access(conf)
  local client = http.new()
  client:set_timeouts(conf.connect_timeout, conf.send_timeout, conf.read_timeout)

  -- Only forward the Authorization header
  local res, err = client:request_uri(conf.url, {
    method = "POST",  -- external auth should just verify, not replay the whole request
    headers = {
      ["Authorization"] = kong.request.get_header("authorization")
    },
    ssl_verify = false  -- optional, if you're using HTTP or self-signed HTTPS
  })

  if not res then
    return kong.response.exit(500, { message = err })
  end

  if res.status ~= 200 then
    return kong.response.exit(401, { message = "Unauthorized" })
  end

  local body, decode_err = cjson.decode(res.body or "{}")
  if not body then
    return kong.response.exit(500, { message = "Failed to decode auth response: " .. (decode_err or "nil body") })
  end

  if body.user == nil then
    return kong.response.exit(500, { message = "No 'user' object in auth response" })
  end

  if body.user.id == nil or body.user.role == nil then
    return kong.response.exit(500, { message = "user.id or user.role missing in auth response" })
  end

  -- kong.log.debug("Setting headers: x-user-id=", body.user.id, ", x-user-role=", body.user.role)
  kong.service.request.set_header("x-user-id", body.user.id)
  kong.service.request.set_header("x-user-role", body.user.role)
end

return plugin
