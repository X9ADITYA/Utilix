// Illustrative residential tariff (sample data, not a real utility's rates)
const slabs = [[100, 5], [200, 9], [Infinity, 12]] // [units in slab, rupees per unit]
const FIXED = 120
const FUEL_PER_UNIT = 0.3
const DUTY = 0.16

export function calculateBill(units) {
  let left = units
  let energy = 0
  for (const [size, rate] of slabs) {
    const used = Math.min(left, size)
    energy += used * rate
    left -= used
  }
  const fuel = units * FUEL_PER_UNIT
  const duty = (energy + FIXED + fuel) * DUTY
  return { energy, fixed: FIXED, fuel, duty: Math.round(duty), total: Math.round(energy + FIXED + fuel + duty) }
}
