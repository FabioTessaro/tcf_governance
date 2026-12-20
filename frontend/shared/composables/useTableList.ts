// A lazy DataTable over an sdk list endpoint (BE-API-034): the table asks for
// a page, sorted and filtered; this loads it through useList and hands back
// the rows, each keyed for the table. Phones' "load more" appends.
//
// TODO(core): every app with lists needs this glue; a candidate for core's
// shared/frappe, next to useList (flagged in the phase 1 pull request).
import { computed, type ComputedRef, type Ref, type ShallowRef } from "vue";

import type { DataTableQuery } from "@shared/components/data";
import { useList, type ListFilter, type ResourceError } from "@shared/frappe";

export interface TableList<T> {
  /** The loaded rows, each with the table's `key`. */
  rows: ComputedRef<(T & { key: string | number })[]>;
  total: Ref<number>;
  loading: Ref<boolean>;
  error: ShallowRef<ResourceError | undefined>;
  /** The table's `query` event. */
  onQuery: (query: DataTableQuery) => void;
  /** Load the current page again (after a save). */
  reload: () => Promise<void>;
}

export function useTableList<T>(method: string, keyOf: (row: T) => string | number): TableList<T> {
  const list = useList<T>(method, { immediate: false });

  function onQuery(query: DataTableQuery): void {
    list.rows.value = query.rows;
    list.sort.value = query.sort.map((sort) => ({ field: sort.field, order: sort.order }));
    list.filters.value = Object.fromEntries(
      Object.entries(query.filters).map(([key, filter]): [string, ListFilter] => [
        key,
        {
          values: filter.values ? [...filter.values] : undefined,
          conditions: filter.conditions?.map((condition) => ({ ...condition })),
          join: filter.join,
        },
      ]),
    );
    if (query.append) void list.loadMore();
    else void list.load(query.page);
  }

  return {
    rows: computed(() => list.items.value.map((row) => ({ ...row, key: keyOf(row) }))),
    total: list.total,
    loading: list.loading,
    error: list.error,
    onQuery,
    reload: () => list.load(),
  };
}
