<script setup lang="ts">
// A request the Data Protection Officer records, from any channel
// (SEC-PRIV-004): what is asked, whose data it is (an account, a party that
// is a person, or nobody known: searched by hand), who asks and, for a
// representative, what proves their authority. Emits `saved`.
import { computed, reactive, ref, watch } from "vue";
import { useI18n } from "vue-i18n";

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
import { Button } from "@shared/components/primitives";

import { useSaveForm } from "../../../../shared/composables";
import { createRequest, findSubjects } from "../../api/data_subject_requests.api";
import type {
  RequestIn,
  RequestOut,
  SubjectOption,
} from "../../api/data_subject_requests.api.types";

const emit = defineEmits<{ saved: [request: RequestOut] }>();

const TYPES = [
  "Access",
  "Portability",
  "Rectification",
  "Erasure",
  "Restriction",
  "Other",
] as const;
const CHANNELS = ["Email", "Letter", "Phone", "In person", "Portal", "Other"] as const;
const KINDS = ["user", "party", "none"] as const;

const { t } = useI18n();
const k = (key: string) => t(`tcf_governance.data_subject_requests.${key}`);

const data = reactive({
  request_type: "Access" as RequestIn["request_type"],
  channel: "Email" as RequestIn["channel"],
  received_on: null as string | null,
  subject_kind: "user" as RequestIn["subject_kind"],
  subject: null as string | null,
  requester_name: "",
  requester_email: "",
  on_behalf: false,
  representative_name: "",
  authority_evidence: "",
  details: "",
});

const typeOptions = computed(() => TYPES.map((v) => ({ value: v, label: k(`types.${v}`) })));
const channelOptions = computed(() =>
  CHANNELS.map((v) => ({ value: v, label: k(`channels.${v}`) })),
);
const kindOptions = computed(() => KINDS.map((v) => ({ value: v, label: k(`kinds.${v}`) })));

const subjects = ref<SubjectOption[]>([]);
const searching = ref(false);
async function search(text: string): Promise<void> {
  if (data.subject_kind === "none") return;
  searching.value = true;
  try {
    subjects.value = (await findSubjects(data.subject_kind, text)).items;
  } finally {
    searching.value = false;
  }
}
watch(
  () => data.subject_kind,
  () => {
    data.subject = null;
    subjects.value = [];
    void search("");
  },
  { immediate: true },
);
const subjectOptions = computed(() =>
  subjects.value.map((o) => ({ value: o.value, label: o.label, meta: o.value })),
);
watch(
  () => data.subject,
  (value) => {
    const found = subjects.value.find((o) => o.value === value);
    if (found && !data.requester_name) data.requester_name = found.label;
  },
);

const { pending, message, errors, save } = useSaveForm();
async function submit(): Promise<void> {
  let saved: RequestOut | undefined;
  const ok = await save(async () => {
    saved = await createRequest({
      request_type: data.request_type,
      channel: data.channel,
      received_on: data.received_on,
      subject_kind: data.subject_kind,
      user: data.subject_kind === "user" ? data.subject : null,
      party: data.subject_kind === "party" ? data.subject : null,
      requester_name: data.requester_name,
      requester_email: data.requester_email || null,
      on_behalf: data.on_behalf,
      representative_name: data.on_behalf ? data.representative_name || null : null,
      authority_evidence: data.on_behalf ? data.authority_evidence || null : null,
      details: data.details || null,
    });
  });
  if (ok && saved) emit("saved", saved);
}
</script>

<template>
  <Form :errors="errors" :message="message" fluid @submit="submit">
    <Stack gap="4">
      <FormField :label="k('fields.request_type')" name="request_type" required>
        <Select v-model="data.request_type" :options="typeOptions" />
      </FormField>
      <FormField :label="k('fields.channel')" name="channel" required>
        <Select v-model="data.channel" :options="channelOptions" />
      </FormField>
      <FormField
        :label="k('fields.received_on')"
        :helper="k('received_helper')"
        name="received_on"
        optional
      >
        <DatePicker v-model="data.received_on" mode="datetime" />
      </FormField>
      <FormField :label="k('fields.subject_kind')" name="subject_kind" required>
        <SelectButton v-model="data.subject_kind" :options="kindOptions" />
      </FormField>
      <FormField
        v-if="data.subject_kind !== 'none'"
        :label="k(`fields.${data.subject_kind}`)"
        :name="data.subject_kind"
        required
      >
        <Select
          v-model="data.subject"
          :options="subjectOptions"
          :loading="searching"
          filter="field"
          remote
          @search="search"
        />
      </FormField>
      <FormField :label="k('fields.requester_name')" name="requester_name" required>
        <InputText v-model="data.requester_name" autocomplete="off" />
      </FormField>
      <FormField
        :label="k('fields.requester_email')"
        :helper="k('email_helper')"
        name="requester_email"
        optional
      >
        <InputText v-model="data.requester_email" type="email" autocomplete="off" />
      </FormField>
      <Checkbox v-model="data.on_behalf" :label="k('fields.on_behalf')" />
      <template v-if="data.on_behalf">
        <FormField :label="k('fields.representative_name')" name="representative_name" required>
          <InputText v-model="data.representative_name" autocomplete="off" />
        </FormField>
        <FormField
          :label="k('fields.authority_evidence')"
          :helper="k('evidence_helper')"
          name="authority_evidence"
          required
        >
          <TextArea v-model="data.authority_evidence" />
        </FormField>
      </template>
      <FormField :label="k('fields.details')" name="details" optional>
        <TextArea v-model="data.details" />
      </FormField>
      <Button
        :label="k('record')"
        :loading-label="t('tcf_governance.common.saving')"
        :loading="pending"
        type="submit"
        severity="primary"
        fill="solid"
      />
    </Stack>
  </Form>
</template>
