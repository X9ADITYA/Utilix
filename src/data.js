// All sample data. Every screen should read from this file.
export const exceptions = [
  { id: 1, customer: 'Kavita Rao', type: 'Negative reading', severity: 'High' },
  { id: 2, customer: 'R. Pawar', type: 'Usage spike', severity: 'High' },
  { id: 3, customer: 'S. Kulkarni', type: 'Missing reading', severity: 'Medium' },
  { id: 4, customer: 'A. Shaikh', type: 'Zero usage', severity: 'Medium' },
  { id: 5, customer: 'M. Joshi', type: 'Missing reading', severity: 'Medium' },
  { id: 6, customer: 'Deccan Stores', type: 'Usage spike', severity: 'High' },
]

export const outage = { zone: 'Zone 3', homes: 800, status: 'Crew sent' }

export const stats = {
  customers: 1240, metersOnline: '1,198', billsThisCycle: 1180,
  revenue: '₹24.6 L', collected: '78%', tickets: 22,
  accuracy: '96%', billsReady: 8,
}

export const pipeline = [
  { stage: 'Data', count: 1226, state: 'done' },
  { stage: 'Validate', count: exceptions.length, state: 'pending' },
  { stage: 'Bill', count: 8, state: 'todo' },
  { stage: 'Pay', count: 0, state: 'todo' },
]

export const usageByZone = [
  { zone: 'Zone 1', units: 82000 },
  { zone: 'Zone 2', units: 96000 },
  { zone: 'Zone 3', units: 61000 },
  { zone: 'Zone 4', units: 74000 },
]

// Main dashboard (values taken from the design mockup)
export const kpis = [
  { id: 'customers', label: 'Total Customers', value: '124,850', change: '2.5%', up: true },
  { id: 'consumption', label: 'Total Consumption', value: '36.7 GWh', change: '3.1%', up: true },
  { id: 'collection', label: 'Collection Rate', value: '97.4%', change: '0.6%', up: true },
  { id: 'exceptions', label: 'Exceptions', value: '142', change: '12.3%', up: false },
]

const current = [17, 20.5, 23.5, 26.5, 30, 25, 21, 27.5, 31, 28.5, 30.5, 30.5, 36, 31.5]
const last = [15, 17, 20, 22, 25, 23, 19, 22, 26, 25, 27, 26, 29, 28]
const days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
export const usageTrend = current.map((v, i) => ({
  i, day: i % 2 === 0 ? days[i / 2] : '', current: v, last: last[i],
}))
