<script setup lang="ts">
// One audit event in full: when, what, who (and who impersonated them), from
// where, on which record; the reason; the fields it changed, before and
// after; its other data; and its place in the chain.
import { computed } from "vue";
import { useI18n } from "vue-i18n";

import { ChangeList, type FieldChange } from "@shared/components/data";

import { formatTimestamp } from "../../../../shared/utils";
import type { AuditEventOut } from "../../api/audit_trail.api.types";

const props = defineProps<{ event: AuditEventOut }>();

const { t, locale } = useI18n();

/** The server writes this for a secret's value: only that it changed. */
const HIDDEN = "*****";

const changes = computed<FieldChange[]>(() =>
  Object.entries(props.event.changes ?? {}).map(([field, pair]) => {
    const [before, after] = Array.isArray(pair) ? pair : [undefined, pair];
    return { field, before, after };
  }),
);

const facts = computed(() =>
  [
    ["time", formatTimestamp(props.event.timestamp, locale.value)],
    ["event", props.event.event],
    ["category", t(`tcf_governance.audit_trail.categories.${props.event.category}`)],
    ["user", props.event.user],
    ["impersonated_by", props.event.impersonated_by],
    ["channel", t(`tcf_governance.audit_trail.channels.${props.event.channel}`)],
    ["record", [props.event.ref_doctype, props.event.ref_name].filter(Boolean).join(" · ")],
    ["reason", props.event.reason],
    ["ip", props.event.ip],
    ["trace", props.event.trace_id],
    [
      "chain",
      t("tcf_governance.audit_trail.detail.position", {
        stream: props.event.stream,
        seq: props.event.seq,
      }),
    ],
  ].filter((fact): fact is [string, string] => Boolean(fact[1])),
);

const data = computed(() =>
  props.event.data && Object.keys(props.event.data).length
    ? JSON.stringify(props.event.data, null, 2)
    : undefined,
);
</script>

<template>
  <div class="audit-event-detail">
    <dl class="audit-event-facts">
      <div v-for="[key, value] in facts" :key="key" class="audit-event-fact">
        <dt>{{ t(`tcf_governance.audit_trail.detail.${key}`) }}</dt>
        <dd>{{ value }}</dd>
      </div>
    </dl>
    <section v-if="changes.length" class="audit-event-section">
      <h3 class="audit-event-heading">{{ t("tcf_governance.audit_trail.detail.changes") }}</h3>
      <ChangeList :changes="changes" :hidden-value="HIDDEN" />
    </section>
    <section v-if="data" class="audit-event-section">
      <h3 class="audit-event-heading">{{ t("tcf_governance.audit_trail.detail.data") }}</h3>
      <pre class="audit-event-data">{{ data }}</pre>
    </section>
  </div>
</template>

<style scoped lang="scss" src="./AuditEventDetail.scss"></style>
