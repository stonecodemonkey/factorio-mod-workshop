-- Plain Lua with no game calls, so it can be tested by itself.
local counts = {}
function counts.add(all, key, n) all[key] = (all[key] or 0) + n end
return counts
