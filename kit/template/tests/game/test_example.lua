-- Game tests: a real game with a player, on an empty test surface.
-- t.after(ticks, step) waits. A test with "before" and "after" reloads the mods in between.
return {
  ["an assembler makes the example item"] = function(t)
    local m = t.surface.create_entity({ name = "assembling-machine-2", position = { 5, 5 }, force = t.player.force })
    t.surface.create_entity({ name = "electric-energy-interface", position = { 10, 5 }, force = t.player.force })
    t.surface.create_entity({ name = "substation", position = { 8, 9 }, force = t.player.force })
    m.set_recipe("@NAME@-example")
    m.insert({ name = "iron-plate", count = 4 })
    t.after(300, function() t.equal(m.products_finished, 2, "crafts") end)
  end,
  ["the item survives save and reload"] = {
    before = function(t) t.player.insert({ name = "@NAME@-example", count = 3 }) end,
    after = function(t) t.equal(t.player.get_item_count("@NAME@-example"), 3) end,
  },
}
