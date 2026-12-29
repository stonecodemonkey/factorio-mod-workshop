-- What the mod adds to the game: replace this example with your own.
data:extend({
  {
    type = "item",
    name = "@NAME@-example",
    icon = "__base__/graphics/icons/iron-gear-wheel.png",
    subgroup = "intermediate-product",
    stack_size = 50,
  },
  {
    type = "recipe",
    name = "@NAME@-example",
    enabled = true,
    energy_required = 1,
    ingredients = { { type = "item", name = "iron-plate", amount = 2 } },
    results = { { type = "item", name = "@NAME@-example", amount = 1 } },
  },
})
