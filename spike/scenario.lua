-- Stage 0 test scenario. script.test_arg is "<token>|<case>".
local token, case = string.match(script.test_arg or "", "^([^|]*)|(.*)$")
token, case = token or "none", case or "none"
local lines = {}
local since_load = 0 -- a plain local: starts again whenever the scripts are loaded afresh
local function out(k, v) lines[#lines + 1] = k .. "=" .. tostring(v) end
local function finish(ok)
  out("passed", ok)
  out("token", token) -- last, so a half-written file never counts
  helpers.write_file("spike/" .. case .. ".txt", table.concat(lines, "\n") .. "\n", false)
  script.finish_test(ok)
end

script.on_event(defines.events.on_tick, function()
  storage.ticks = (storage.ticks or 0) + 1
  since_load = since_load + 1
  if case == "reload_mods" then
    if storage.ticks == 5 then
      storage.marker = "kept"
      remote.call("mw-stateful", "set", "kept")
      game.reload_mods()
    elseif storage.ticks == 20 then
      local s = remote.call("mw-stateful", "get")
      out("marker", storage.marker)
      out("scenario_ticks_since_load", since_load)
      out("mod_storage", s.stored)
      out("mod_unsaved_local", s.unsaved)
      out("mod_on_load_ran", s.on_load_ran)
      finish(storage.marker == "kept" and since_load < 20 and s.stored == "kept" and s.unsaved == nil and s.on_load_ran)
    end
    return
  end
  if case == "save" then
    if storage.ticks == 5 then storage.marker = "kept"; game.auto_save("mwspike") end
    if storage.ticks == 180 then finish(true) end
    return
  elseif case == "reload" then
    storage.reload_ticks = (storage.reload_ticks or 0) + 1
    if storage.reload_ticks == 5 then
      out("marker", storage.marker)
      finish(storage.marker == "kept")
    end
    return
  end
  if storage.ticks ~= 5 or case == "never" then return end
  if case == "error" then error("planted runtime error") end
  if case == "loop" then while true do end end
  if case == "fail" then finish(false) return end

  local player = game.players[1]
  out("players", #game.players)
  out("character", player and player.character ~= nil)
  for name, version in pairs(script.active_mods) do out("mod." .. name, version) end

  if case == "gui" then
    local b = player.gui.screen.add({ type = "button", name = "spike_button", caption = "x" })
    out("gui_added", b.valid)
    local r = remote.call("mw-helper", "run", player.index)
    out("click_ok", r.ok)
    out("click_detail", r.detail)
    finish(r.ok)
  elseif case == "nocontrol" then
    local interface = remote.interfaces["mw-helper"] ~= nil
    local item = prototypes.item["mw-data-item"] ~= nil
    out("has_interface", interface)
    out("item_exists", item)
    finish(item and not interface)
  elseif case == "lua" then
    local r = remote.call("mw-lua", "results")
    for k, v in pairs(r) do out(k, v) end
    finish(r.good_file == "ok" and r.bad_file ~= "ok" and r.unit == "ok")
  else
    finish(true)
  end
end)
