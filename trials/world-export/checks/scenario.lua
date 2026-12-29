-- Hidden check: builds a world with known names, triggers the mod, waits, and ends the game.
-- check.py then reads whatever file the mod wrote.
local TOKEN, V = require("token"), require("variant")
local seen = {}

local function finish(ok, detail)
  storage.done = true
  helpers.write_file("modkit/result.json", helpers.table_to_json({ token = TOKEN, passed = ok, tests = {
    { name = V.name, ok = ok, detail = detail, notes = seen } } }), false)
  script.finish_test(ok)
end

local function build()
  local s, f = game.surfaces["trial"], game.forces.player
  local function stop(x, name, limit)
    local e = assert(s.create_entity{ name = "train-stop", position = { x, 3 }, direction = defines.direction.east, force = f, raise_built = true })
    e.backer_name = name
    if limit then e.trains_limit = limit end
    return e
  end
  for x = -19, 41, 2 do
    assert(s.create_entity{ name = "straight-rail", position = { x, 1 }, direction = defines.direction.east, force = f, raise_built = true })
  end
  storage.stop = stop(5, "Trial Iron Pickup", 7)
  stop(25, "Trial Copper Drop")
  local loco = assert(s.create_entity{ name = "locomotive", position = { -9, 1 }, direction = defines.direction.east, force = f, raise_built = true })
  local schedule = loco.train.get_schedule()
  schedule.group = "Trial Ore Trains"
  schedule.add_record({ station = "Trial Iron Pickup" })
  schedule.add_interrupt({ name = "Trial Refuel", inside_interrupt = false,
    conditions = { { type = "item_count", compare_type = "and", condition = { first_signal = { type = "item", name = "coal" }, comparator = "<", constant = 13 } } },
    targets = { { station = "Trial Fuel Depot" } } })
  f.create_logistic_group("Trial Mall")
  local chest = assert(s.create_entity{ name = "requester-chest", position = { 0, -10 }, force = f, raise_built = true })
  local section = assert(chest.get_logistic_sections().add_section("Trial Mall"))
  section.set_slot(1, { value = { type = "item", name = "iron-gear-wheel", quality = "normal", comparator = "=" }, min = 37, import_from = "nauvis" })
  if V.space then
    local p = assert(f.create_space_platform({ name = "Trial Platform", planet = "nauvis", starter_pack = "space-platform-starter-pack" }))
    p.apply_starter_pack()
  end
end

local function trigger()
  for _, line in ipairs(remote.call("trial-inside", "trigger", 1)) do seen[#seen + 1] = line end
end

local steps = {
  [5] = function() if V.build then build() end end,
  [20] = function()
    if V.research then
      local f = game.forces.player
      f.technologies["automation"].researched = true
      if V.space then f.unlock_space_location("vulcanus") end
    end
  end,
  [30] = function() if V.reload then game.reload_mods() end end,
  [40] = trigger,
  [200] = function()
    if V.twice then storage.stop.trains_limit = 9; trigger() end
  end,
  [400] = function() finish(true) end,
}

script.on_init(function()
  local s = game.create_surface("trial")
  s.generate_with_lab_tiles = true
  s.request_to_generate_chunks({ 0, 0 }, 3)
  s.force_generate_chunk_requests()
end)

script.on_event(defines.events.on_tick, function(e)
  local step = steps[e.tick]
  if not step or storage.done then return end
  local ok, err = pcall(step)
  if not ok then finish(false, "tick " .. e.tick .. ": " .. tostring(err)) end
end)
