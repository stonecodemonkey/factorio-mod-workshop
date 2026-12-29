-- What the mod does while the game runs: this example counts the example items each player crafts.
local counts = require("counts")

script.on_init(function() storage.crafted = {} end)

script.on_event(defines.events.on_player_crafted_item, function(e)
  if e.item_stack.valid_for_read and e.item_stack.name == "@NAME@-example" then
    counts.add(storage.crafted, e.player_index, e.item_stack.count)
  end
end)
