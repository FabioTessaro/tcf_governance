<script setup lang="ts">
// A security incident's form (SEC-INC-001…004): what happened, how serious,
// whether personal data is involved (core then opens the breach task and
// sets the 72-hour deadline) or a vulnerability is actively exploited (the
// CRA deadlines), and when each report was sent. Core computes the
// deadlines; nothing is sent from here. Read-only for the Auditor and for
// an incident the reader may not change.
import { computed, reactive } from "vue";
import { useI18n } from "vue-i18n";

import { Message } from "@shared/components/feedback";
import {
  DatePicker,
  Form,
  FormField,
  InputText,
  Select,
  TextArea,
  ToggleSwitch,
} from "@shared/components/forms";
import { Stack } from "@shared/components/layout";
import { Button } from "@shared/components/primitives";

import { useSaveForm } from "../../../../shared/composables";
import { formatTimestamp, toInstant } from "../../../../shared/utils";
import { saveIncident } from "../../api/security_incidents.api";
import type { IncidentIn, IncidentOut } from "../../api/security_incidents.api.types";

const props = defineProps<{ value?: IncidentOut; editable: boolean }>();
const emit = defineEmits<{ saved: [value: IncidentOut] }>();

const STATUSES = ["Candidate", "Open", "Contained", "Closed", "Dismissed"] as const;
const SEVERITIES = ["Unassessed", "Low", "Medium", "High", "Critical"] as const;
/** Each reporting deadline, with the field recording when it was met. */
const DONE_FIELD = {
  breach_notification_due: "authority_notified_on",
  early_warning_due: "early_warning_sent_on",
  notification_due: "notification_sent_on",
  final_report_due: "final_report_sent_on",
  cra_early_warning_due: "cra_early_warning_sent_on",
  cra_notification_due: "cra_notification_sent_on",
  cra_final_report_due: "cra_final_report_sent_on",
} as const;
type DoneField = (typeof DONE_FIELD)[keyof typeof DONE_FIELD];

const { t, locale } = useI18n();
const k = (key: string, values: Record<string, unknown> = {}) =>
  t(`tcf_governance.security_incidents.${key}`, values);
const changeable = computed(() => props.editable && (props.value?.can_edit ?? true));

const value = props.value;
const data = reactive({
  title: value?.title ?? "",
  status: (value?.status ?? "Open") as NonNullable<IncidentIn["status"]>,
  severity: (value?.severity ?? "Unassessed") as NonNullable<IncidentIn["severity"]>,
  detected_at: toInstant(value?.detected_at),
  personal_data_involved: value?.personal_data_involved ?? false,
  actively_exploited_vulnerability: value?.actively_exploited_vulnerability ?? false,
  affected_systems: value?.affected_systems ?? "",
  affected_data: value?.affected_data ?? "",
  description: value?.description ?? "",
  resolution: value?.resolution ?? "",
  corrective_measure_on: toInstant(value?.corrective_measure_on),
});
const milestones = (value?.milestones ?? []).filter((m) => m.key in DONE_FIELD);
const done = reactive<Partial<Record<DoneField, string | null>>>(
  Object.fromEntries(
    milestones.map((m) => [DONE_FIELD[m.key as keyof typeof DONE_FIELD], toInstant(m.done_on)]),
  ),
);
const fieldOf = (key: string) => DONE_FIELD[key as keyof typeof DONE_FIELD];

const statusOptions = computed(() =>
  STATUSES.map((v) => ({ value: v, label: k(`statuses.${v}`) })),
);
const severityOptions = computed(() =>
  SEVERITIES.map((v) => ({ value: v, label: k(`severities.${v}`) })),
);

const { pending, message, errors, save } = useSaveForm();
async function submit(): Promise<void> {
  let stored: IncidentOut | undefined;
  const ok = await save(async () => {
    stored = await saveIncident({
      name: value?.name ?? null,
      title: data.title,
      status: data.status,
      severity: data.severity,
      detected_at: data.detected_at,
      personal_data_involved: data.personal_data_involved,
      actively_exploited_vulnerability: data.actively_exploited_vulnerability,
      affected_systems: data.affected_systems || null,
      affected_data: data.affected_data || null,
      description: data.description || null,
      resolution: data.resolution || null,
      corrective_measure_on: data.corrective_measure_on,
      ...done,
    });
  });
  if (ok && stored) emit("saved", stored);
}
</script>

<template>
  <Form :errors="errors" :message="message" fluid @submit="submit">
    <Stack gap="4">
      <Message
        v-if="editable && value && !value.can_edit"
        severity="info"
        :text="k('not_editable')"
      />
      <Message
        v-if="value?.source && value.source !== 'manual'"
        severity="help"
        :text="k('detected_by', { source: k(`sources.${value.source}`) })"
      />
      <FormField :label="k('fields.title')" name="title" required :readonly="!changeable">
        <InputText v-model="data.title" autocomplete="off" />
      </FormField>
      <FormField :label="k('fields.status')" name="status" required :readonly="!changeable">
        <Select v-model="data.status" :options="statusOptions" />
      </FormField>
      <FormField :label="k('fields.severity')" name="severity" required :readonly="!changeable">
        <Select v-model="data.severity" :options="severityOptions" />
      </FormField>
      <FormField
        :label="k('fields.detected_at')"
        :helper="value ? undefined : k('detected_helper')"
        name="detected_at"
        optional
        :readonly="!changeable"
      >
        <DatePicker v-model="data.detected_at" mode="datetime" />
      </FormField>
      <ToggleSwitch
        v-model="data.personal_data_involved"
        :label="k('fields.personal_data_involved')"
        :description="k('personal_data_help')"
        :readonly="!changeable"
      />
      <ToggleSwitch
        v-model="data.actively_exploited_vulnerability"
        :label="k('fields.actively_exploited_vulnerability')"
        :description="k('exploited_help')"
        :readonly="!changeable"
      />
      <FormField
        :label="k('fields.affected_systems')"
        name="affected_systems"
        optional
        :readonly="!changeable"
      >
        <TextArea v-model="data.affected_systems" />
      </FormField>
      <FormField
        :label="k('fields.affected_data')"
        name="affected_data"
        optional
        :readonly="!changeable"
      >
        <TextArea v-model="data.affected_data" />
      </FormField>
      <FormField
        :label="k('fields.description')"
        name="description"
        optional
        :readonly="!changeable"
      >
        <TextArea v-model="data.description" />
      </FormField>
      <FormField :label="k('fields.resolution')" name="resolution" optional :readonly="!changeable">
        <TextArea v-model="data.resolution" />
      </FormField>
      <FormField
        :label="k('fields.corrective_measure_on')"
        name="corrective_measure_on"
        optional
        :readonly="!changeable"
      >
        <DatePicker v-model="data.corrective_measure_on" mode="datetime" />
      </FormField>
      <template v-if="milestones.length">
        <h3 class="incident-form-heading">{{ k("milestones") }}</h3>
        <p class="incident-form-help">{{ k("milestones_help") }}</p>
        <FormField
          v-for="milestone in milestones"
          :key="milestone.key"
          :label="k(`milestone.${milestone.key}`)"
          :helper="
            k(milestone.overdue ? 'due_overdue' : 'due_on', {
              due: formatTimestamp(milestone.due, locale),
            })
          "
          :name="fieldOf(milestone.key)"
          optional
          :readonly="!changeable"
        >
          <DatePicker v-model="done[fieldOf(milestone.key)]" mode="datetime" />
        </FormField>
      </template>
      <Button
        v-if="changeable"
        :label="t('tcf_governance.common.save')"
        :loading-label="t('tcf_governance.common.saving')"
        :loading="pending"
        type="submit"
        severity="primary"
        fill="solid"
      />
    </Stack>
  </Form>
</template>

<style scoped lang="scss" src="./IncidentForm.scss"></style>
