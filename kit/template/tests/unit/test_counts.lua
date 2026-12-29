-- Unit tests: plain Lua, no game calls.
local counts = require("counts")
return {
  ["adds to nothing and to something"] = function()
    local all = {}
    counts.add(all, 1, 2)
    counts.add(all, 1, 3)
    assert(all[1] == 5, "got " .. tostring(all[1]))
  end,
}
