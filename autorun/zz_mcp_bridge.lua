-- CE MCP Bridge autoload (portable)
-- Place this file in <CE dir>\autorun\ ; CE loads it at startup.
-- If the bridge file is missing, it silently does nothing (no error dialog).
local function ceRoot()
  -- 1) official API if available
  if type(getCheatEngineDir) == 'function' then
    local ok, d = pcall(getCheatEngineDir)
    if ok and type(d) == 'string' and #d > 2 then return d end
  end
  -- 2) derive CE root from this file's own path
  local src = tostring((debug.getinfo(1, 'S') or {}).source or ''):gsub('^@', '')
  local dir = src:match('^(.*)[\\/][^\\/]*$') or ''
  local lower = dir:lower()
  if lower:sub(-8) == '\\autorun' or lower:sub(-8) == '/autorun' then
    dir = dir:match('^(.*)[\\/][^\\/]*$') or ''
  end
  return dir
end

local root = ceRoot()
local sep = '\\'
local candidates = {}

if root ~= '' then
  candidates[#candidates + 1] = root .. sep .. 'MCP' .. sep .. 'MCP_Server' .. sep .. 'ce_mcp_bridge.lua'
  candidates[#candidates + 1] = root .. sep .. 'MCP' .. sep .. 'cheatengine-mcp-bridge-main' .. sep .. 'MCP_Server' .. sep .. 'ce_mcp_bridge.lua'
end
candidates[#candidates + 1] = 'MCP' .. sep .. 'MCP_Server' .. sep .. 'ce_mcp_bridge.lua'
candidates[#candidates + 1] = 'MCP' .. sep .. 'cheatengine-mcp-bridge-main' .. sep .. 'MCP_Server' .. sep .. 'ce_mcp_bridge.lua'

for _, path in ipairs(candidates) do
  local f = io.open(path, 'r')
  if f then
    f:close()
    local ok, err = pcall(dofile, path)
    if not ok then print('[CE-MCP] bridge load failed: ' .. tostring(err)) end
    return
  end
end
-- no MCP installed: stay silent
