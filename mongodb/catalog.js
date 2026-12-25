// Run with mongosh. Only the portfolio collection in retail_demo is updated.
const items = db.getSiblingDB("retail_demo").portfolio_catalog;
const sample = [
  { _id: 10, type: "accessory", model: "Cable" },
  { _id: 12, type: "phone", model: "Pulse", screenInches: 6.1 },
  { _id: 14, type: "phone", model: "Arc", screenInches: 6.5 },
  { _id: 16, type: "tablet", model: "Panel", screenInches: 10.2 }
];
items.bulkWrite(sample.map(item => ({
  updateOne: { filter: { _id: item._id }, update: { $setOnInsert: item }, upsert: true }
})));
items.createIndex({ type: 1, screenInches: 1 });
printjson(items.find({type: "phone", screenInches: {$gte: 6.3}}, {_id: 0, model: 1}).toArray());
printjson(items.aggregate([
  { $match: { screenInches: { $type: "number" } } },
  { $group: { _id: "$type", models: { $sum: 1 }, meanInches: { $avg: "$screenInches" } } },
  { $sort: { _id: 1 } }
]).toArray());
