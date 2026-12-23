<script setup lang="ts">
// One step of a request (SEC-PRIV-004), in a dialog: what the step needs
// (a note, a reason, how identity was checked, the answer sent, …) and what
// it will do. Erasure says it cannot be undone. The server decides whether
// the step is allowed; its refusal shows in the dialog. Emits `done` with the
// request as it now stands.
import { computed, reactive, watch } from "vue";
import { useI18n } from "vue-i18n";

import { Message } from "@shared/components/feedback";
import {
  Checkbox,
  DatePicker,
  Form,
  FormField,
  InputText,
  Select,
  SelectButton,
  TextArea,
} from "@shared/components/forms";
import { Stack } from "@shared/components/layout";
import { Dialog } from "@shared/components/overlays";

import { useSaveForm } from "../../../../shared/composables";
import { act, type RequestAction } from "../../api/data_subject_requests.api";
import type { RecordOut, RequestOut } from "../../api/data_subject_requests.api.types";

/** A request's step, or an exemption of one of its records. */
export type DialogAction = RequestAction | "set_exemption";

const props = defineProps<{
  request: RequestOut;
  /** The step; undefined: closed. */
  action?: DialogAction;
  /** The record to exempt (set_exemption). */
  record?: RecordOut;
}>();
const emit = defineEmits<{ done: [request: RequestOut]; close: [] }>();

const IDENTITY_METHODS = ["Known contact details", "Document shown, not kept", "Other"] as const;
const RESPONSE_CHANNELS = ["Email", "Letter", "Portal", "Other"] as const;
const EXEMPTIONS = ["Legal retention", "Legal claims", "Third-party rights", "Legal hold"] as const;

const { t } = useI18n();
const k = (key: string, values: Record<string, unknown> = {}) =>
  t(`tcf_governance.data_subject_requests.${key}`, values);

const blank = () => ({
  note: "",
  reason: "",
  method: "Known contact details" as (typeof IDENTITY_METHODS)[number],
  export_format: "pdf" as "pdf" | "json",
  told_on: null as string | null,
  summary: "",
  channel: "Email" as (typeof RESPONSE_CHANNELS)[number],
  recipients_note: "",
  duplicate_of: "",
  excessive: false,
  exemption: "" as "" | (typeof EXEMPTIONS)[number],
});
const data = reactive(blank());

const { pending, message, errors, save, reset } = useSaveForm();
watch(
  () => props.action,
  () => {
    Object.assign(data, blank());
    if (props.record) {
      data.exemption = (props.record.exemption ?? "") as typeof data.exemption;
      data.note = props.record.exemption_note ?? "";
    }
    reset();
  },
  { immediate: true },
);

const open = computed({
  get: () => props.action !== undefined,
  set: (value) => {
    if (!value) emit("close");
  },
});

const exports = computed(
  () =>
    props.action === "execute" && ["Access", "Portability"].includes(props.request.request_type),
);
const erases = computed(
  () => props.action === "execute" && props.request.request_type === "Erasure",
);

const has = (...actions: DialogAction[]) =>
  props.action !== undefined && actions.includes(props.action);
const withNote = computed(() => has("ask_requester", "resume", "verify_identity", "restrict"));
const withReason = computed(() => has("lift_restriction", "extend", "reject", "withdraw"));
const withToldOn = computed(() => has("lift_restriction", "extend"));

const methodOptions = computed(() =>
  IDENTITY_METHODS.map((v) => ({ value: v, label: k(`identity_methods.${v}`) })),
);
const channelOptions = computed(() =>
  RESPONSE_CHANNELS.map((v) => ({ value: v, label: k(`channels.${v}`) })),
);
const formatOptions = computed(() => [
  { value: "pdf", label: k("formats.pdf") },
  { value: "json", label: k("formats.json") },
]);
const exemptionOptions = computed(() =>
  EXEMPTIONS.map((v) => ({ value: v, label: k(`exemptions.${v}`) })),
);

const optional = (value: string) => value.trim() || null;

function payload(): Record<string, unknown> {
  const name = props.request.name;
  switch (props.action) {
    case "ask_requester":
    case "resume":
    case "restrict":
      return { name, note: optional(data.note) };
    case "verify_identity":
      return { name, method: data.method, note: optional(data.note) };
    case "execute":
      return { name, export_format: exports.value ? data.export_format : null };
    case "lift_restriction":
    case "extend":
      return { name, reason: data.reason, told_on: data.told_on };
    case "send_response":
      return { name, summary: data.summary, channel: data.channel };
    case "close":
      return { name, recipients_note: optional(data.recipients_note) };
    case "reject":
      return {
        name,
        reason: data.reason,
        duplicate_of: optional(data.duplicate_of),
        excessive: data.excessive,
      };
    case "withdraw":
      return { name, reason: data.reason };
    case "set_exemption":
      return {
        name,
        row: props.record?.row,
        exemption: data.exemption,
        note: data.exemption ? optional(data.note) : null,
      };
    default:
      return { name };
  }
}

async function submit(): Promise<void> {
  const action = props.action;
  if (!action) return;
  let saved: RequestOut | undefined;
  const ok = await save(async () => {
    saved = await act(action, payload());
  });
  if (ok && saved) emit("done", saved);
}

const title = computed(() => (props.action ? k(`actions.${props.action}.title`) : ""));
const intro = computed(() => (props.action ? k(`actions.${props.action}.intro`) : ""));
const danger = computed(() => erases.value || has("reject"));
</script>

<template>
  <Dialog
    v-model:open="open"
    :title="title"
    :subtitle="record ? `${record.ref_doctype} · ${record.ref_name}` : request.name"
    size="m"
    :primary-label="action ? k(`actions.${action}.confirm`) : ''"
    :primary-severity="danger ? 'danger' : 'primary'"
    :primary-loading="pending"
    :cancel-label="t('tcf_governance.common.cancel')"
    @primary="submit"
  >
    <Form :errors="errors" :message="message" fluid @submit="submit">
      <Stack gap="4">
        <Message
          :severity="erases ? 'danger' : 'info'"
          :text="erases ? k('actions.execute.erasure') : intro"
        />
        <FormField
          v-if="has('verify_identity')"
          :label="k('fields.identity_method')"
          name="method"
          required
        >
          <Select v-model="data.method" :options="methodOptions" />
        </FormField>
        <FormField v-if="exports" :label="k('fields.export_format')" name="export_format" required>
          <SelectButton v-model="data.export_format" :options="formatOptions" />
        </FormField>
        <FormField
          v-if="has('set_exemption')"
          :label="k('fields.exemption')"
          :helper="k('exemption_helper')"
          name="exemption"
          optional
        >
          <Select v-model="data.exemption" :options="exemptionOptions" clearable />
        </FormField>
        <FormField
          v-if="withNote || (has('set_exemption') && data.exemption)"
          :label="k('fields.note')"
          name="note"
          optional
        >
          <TextArea v-model="data.note" />
        </FormField>
        <FormField v-if="withReason" :label="k('fields.reason')" name="reason" required>
          <TextArea v-model="data.reason" />
        </FormField>
        <FormField
          v-if="withToldOn"
          :label="k('fields.told_on')"
          :helper="k('told_on_helper')"
          name="told_on"
          optional
        >
          <DatePicker v-model="data.told_on" mode="datetime" />
        </FormField>
        <template v-if="has('send_response')">
          <FormField
            :label="k('fields.response_summary')"
            :helper="k('summary_helper')"
            name="summary"
            required
          >
            <TextArea v-model="data.summary" />
          </FormField>
          <FormField :label="k('fields.response_channel')" name="channel" required>
            <Select v-model="data.channel" :options="channelOptions" />
          </FormField>
        </template>
        <FormField
          v-if="has('close')"
          :label="k('fields.recipients_note')"
          :helper="k('recipients_helper')"
          name="recipients_note"
          optional
        >
          <TextArea v-model="data.recipients_note" />
        </FormField>
        <template v-if="has('reject')">
          <FormField
            :label="k('fields.duplicate_of')"
            :helper="k('duplicate_helper')"
            name="duplicate_of"
            optional
          >
            <InputText v-model="data.duplicate_of" autocomplete="off" />
          </FormField>
          <Checkbox v-model="data.excessive" :label="k('fields.excessive')" />
        </template>
      </Stack>
    </Form>
  </Dialog>
</template>
