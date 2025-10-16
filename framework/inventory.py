from .item import Item


class Inventory(list[Item]):
    def __init__(self, starting_inventory: list[Item]):
        super().__init__(starting_inventory)
        self._build_lookup()

    def add(self, item: Item):
        super().append(item)
        self._build_lookup()

    def remove(self, item: Item):
        super().remove(item)
        self._build_lookup()

    def get(self, name: str) -> Item | None:
        return self._item_lookup.get(name)

    def _build_lookup(self):
        self._item_lookup = {}
        for item in self:
            self._item_lookup[item.name] = item
            for alias in item.aliases:
                self._item_lookup[alias] = item
