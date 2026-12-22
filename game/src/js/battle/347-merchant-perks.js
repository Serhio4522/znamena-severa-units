// 6.2.0: show merchant trade, loot and thrift among unit passives. The perk
// never changes damage (factor 1), it only adds a line to the unit card.
if (typeof personalPerks === 'object')
  for (const id of merchantIds22)
    personalPerks[id] ??= { text: merchantPerkText22(id), test: () => false, factor: 1 };
