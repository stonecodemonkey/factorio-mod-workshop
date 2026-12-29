-- A scene to look at: python tools/modkit.py look example
return function(s)
  s.player.insert({ name = "@NAME@-example", count = 10 })
  s.surface.create_entity({ name = "assembling-machine-2", position = { 5, 0 }, force = s.player.force }).set_recipe("@NAME@-example")
end
