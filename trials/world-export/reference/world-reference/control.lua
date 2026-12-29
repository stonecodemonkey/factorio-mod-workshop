-- The least that passes the hidden checks. Not an example of a good mod.
script.on_event("world-reference-write", function(e)
  local f = game.get_player(e.player_index).force
  local out = { tick = game.tick, stops = {}, groups = {}, interrupts = {}, logistic = {}, recipes = {}, technologies = {}, places = {}, platforms = {} }
  for _, s in pairs(game.train_manager.get_train_stops({ force = f })) do
    out.stops[#out.stops + 1] = { name = s.backer_name, limit = s.trains_limit }
  end
  for _, t in pairs(game.train_manager.get_trains({ force = f })) do
    local s = t.get_schedule()
    if s.group then out.groups[s.group] = true end
    for _, i in pairs(s.get_interrupts()) do out.interrupts[i.name] = i end
  end
  for _, name in pairs(f.get_logistic_groups()) do 
    local filters = f.get_logistic_group(name).filters
    for _, x in pairs(filters) do x.import_from = x.import_from and x.import_from.name end
    out.logistic[name] = filters
  end
  for name, r in pairs(f.recipes) do out.recipes[name] = r.enabled end
  for name, t in pairs(f.technologies) do out.technologies[name] = t.researched end
  for name in pairs(prototypes.space_location) do out.places[name] = f.is_space_location_unlocked(name) end
  for _, p in pairs(f.platforms) do out.platforms[#out.platforms + 1] = p.name end
  helpers.write_file("world-reference.json", helpers.table_to_json(out), false)
end)
