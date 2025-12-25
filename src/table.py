from copy import deepcopy


class Row:
    # data: Map/Map16
    def __init__(self, index, data):
        self._index = index
        self._values = dict()
        for k, v in data.value.items():
            self._values[k.value] = v
            assert not hasattr(self, k.value)
            if isinstance(v.value, list):
                setattr(self, k.value, [elem.value for elem in v.value])
            else:
                setattr(self, k.value, v.value)

    def update(self):
        for k, v in self._values.items():
            if isinstance(v.value, list):
                for elem, data in zip(v.value, getattr(self, k)):
                    elem.value = data
            else:
                v.value = getattr(self, k)

    def iter_items(self):
        for item in self._values.items():
            yield item


class Table:
    def __init__(self, data):
        self._keys = {}
        self._values = {}
        self.overwrite(data)
        self._delete_ids = set()
        self._duplicate_data = {}

    def get_row(self, v_id):
        assert v_id in self._rows
        return self._rows[v_id]

    def del_row(self, v_id):
        assert v_id in self._rows
        assert v_id == self._rows[v_id].m_id
        assert v_id not in self._delete_ids
        self._delete_ids.add(v_id)

    def iter_rows(self):
        for row in self._rows.values():
            if row.m_id in self._delete_ids:
                continue
            yield row

    def duplicate(self, v_id, insert=None):
        assert v_id in self._rows
        index = self._rows[v_id]._index
        row = deepcopy(self._data[index])
        self._max_id += 1
        self._rows[self._max_id] = Row(self._max_id, row)
        if v_id not in self._duplicate_data:
            self._duplicate_data[v_id] = []
        self._duplicate_data[v_id].append([row, self._rows[self._max_id]])
        m_id = next(iter(row.value.values()))
        m_id.value = self._max_id
        self._rows[self._max_id].m_id = self._max_id
        return self._rows[self._max_id]

    def update_rows(self):
        self._rows = {}
        self._max_id = -1
        for i, row in enumerate(self._data):
            it = iter(row.value.items())
            k, v = next(it)
            assert k.value == 'm_id'
            assert isinstance(v.value, int)
            self._rows[v.value] = Row(i, row)
            self._max_id = max(self._max_id, v.value)

    def reset_ids(self):
        new_rows = {}
        new_del = {}
        new_data = []
        for i, row in enumerate(self._data):
            curr = 1 + len(new_data)
            m_id = next(iter(row.value.values())).value
            new_rows[curr] = self._rows[m_id]
            new_rows[curr]._index = curr - 1
            new_rows[curr].m_id = curr
            new_data.append(row)
            if m_id in self._duplicate_data:
                assert m_id not in self._delete_ids
                for d, r in self._duplicate_data[m_id]:
                    curr = 1 + len(new_data)
                    new_rows[curr] = r
                    new_rows[curr]._index = curr - 1
                    new_rows[curr].m_id = curr
                    new_data.append(d)
                del self._duplicate_data[m_id]
            elif m_id in self._delete_ids:
                new_del[m_id] = curr

        if len(self._data) < len(new_data):
            self._data += [None] * (len(new_data) - len(self._data))
        elif len(self._data) > len(new_data):
            del self._data[len(new_data):]
        for i, data in enumerate(new_data):
            self._data[i] = data

        self._rows = new_rows
        self._delete_ids = set(new_del.values())

    def overwrite(self, data):
        key, datalist = next(iter(data[0].value.items()))
        assert key.value == 'm_DataList'
        self._data = datalist.value
        self.update_rows()

    def update(self):
        assert not self._duplicate_data
        to_del = sorted(self._delete_ids)
        for m_id in to_del[::-1]:
            row = self._rows[m_id]
            assert row.m_id == m_id
            index = row._index
            data = self._data[index]
            _m_id = next(iter(data.value.values())).value
            del self._rows[m_id]
            del self._data[index]

        for row in self._rows.values():
            row.update()
