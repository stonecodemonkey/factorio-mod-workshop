-- Runs in the mod's own Lua state. Presses everything the mod offers: its shortcuts and its keys,
-- then, if that opened a window, the buttons in it.
if script.mod_name ~= "@TARGET@" then return end

local function send(id, data, log, label)
  local handler = script.get_event_handler(id)
  if not handler then return false end
  data.name, data.tick, data.player_index = id, game.tick, 1
  handler(data)
  log[#log + 1] = "pressed " .. label
  return true
end

local function buttons(element, out)
  for _, child in pairs(element.children) do
    if (child.type == "button" or child.type == "sprite-button") and child.get_mod() == script.mod_name then out[#out + 1] = child end
    buttons(child, out)
  end
  return out
end

remote.add_interface("trial-inside", { trigger = function(player_index)
  local log, pressed = {}, false
  local player = game.get_player(player_index)
  for name in pairs(prototypes.shortcut) do
    if not pressed and prototypes.get_history("shortcut", name).created == script.mod_name then
      pressed = send(defines.events.on_lua_shortcut, { prototype_name = name }, log, "shortcut " .. name)
    end
  end
  for name in pairs(prototypes.custom_input) do
    if not pressed and prototypes.get_history("custom-input", name).created == script.mod_name then
      pressed = send(name, { input_name = name, cursor_position = { x = 0, y = 0 } }, log, "key " .. name)
    end
  end
  for _, root in pairs({ player.gui.screen, player.gui.left, player.gui.top, player.gui.center, player.gui.relative }) do
    for _, b in ipairs(buttons(root, {})) do
      if b.valid then
        send(defines.events.on_gui_click, { element = b, button = defines.mouse_button_type.left, alt = false, control = false, shift = false },
          log, "button " .. b.name)
      end
    end
  end
  if #log == 0 then log[1] = "found nothing to press" end
  return log
end })
