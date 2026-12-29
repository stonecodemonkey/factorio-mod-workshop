-- Inside tests: run in the mod's own state, so they can read its storage and call its handlers.
return {
  ["crafting is counted"] = function(t)
    local before = storage.crafted[t.player.index] or 0
    t.send("on_player_crafted_item", { item_stack = { valid_for_read = true, name = "@NAME@-example", count = 2 } })
    t.equal(storage.crafted[t.player.index], before + 2)
  end,
}
