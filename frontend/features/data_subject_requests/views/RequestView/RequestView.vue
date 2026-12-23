<script setup lang="ts">
// One data-subject request (SEC-PRIV-004): where it stands and by when it
// must be answered; who asked and how their identity was checked; the
// records found and, for an erasure, which are kept and why (Art. 17(3)) and
// which files go; the answer and the timeline. Its steps are the buttons the
// server allows now. Auditors read it without who asked (masked).
import { computed, onMounted, ref, shallowRef } from "vue";
import { useI18n } from "vue-i18n";
import { useRouter } from "vue-router";

import { hasAnyRole } from "@sdk";
import { showToast } from "@shared/composables";
import { StatusIndicator, Timeline, type TimelineEvent } from "@shared/components/data";
import { Message } from "@shared/components/feedback";
import { Form, FormField, InputText, TextArea, ToggleSwitch } from "@shared/components/forms";
import { Stack } from "@shared/components/layout";
import { Button, Tag } from "@shared/components/primitives";
import { boot } from "@shared/frappe";

import { PageHeader } from "../../../../shared/components";
import { useSaveForm } from "../../../../shared/composables";
import { formatTimestamp } from "../../../../shared/utils";
import {
  act,
  exportLink,
  loadRequest,
  type RequestAction,
} from "../../api/data_subject_requests.api";
import type { RecordOut, RequestOut } from "../../api/data_subject_requests.api.types";
import ActionDialog, { type DialogAction } from "../../components/ActionDialog/ActionDialog.vue";
import { useRequestTexts } from "../../composables/useRequestTexts";
import { REQUESTS_ROUTE, requestHandlers } from "../../routes";

const props = defineProps<{ name: string }>();

const { t, locale } = useI18n();
const k = (key: string, values: Record<string, unknown> = {}) =>
  t(`tcf_governance.data_subject_requests.${key}`, values);
const texts = useRequestTexts();
const router = useRouter();
const handles = hasAnyRole(boot.session?.roles ?? [], requestHandlers);

const request = shallowRef<RequestOut>();
const failed = ref(false);
onMounted(async () => {
  try {
    request.value = await loadRequest(props.name);
  } catch {
    failed.value = true;
  }
});

const when = (value?: string | null) => formatTimestamp(value, locale.value);
const open = computed(() =>
  ["Received", "Verifying identity", "Awaiting requester", "In review", "In progress"].includes(
    request.value?.status ?? "",
  ),
);
const reviewing = computed(() => handles && request.value?.status === "In review");
const erasure = computed(() => request.value?.request_type === "Erasure");
const rectifying = computed(
  () =>
    handles &&
    request.value?.request_type === "Rectification" &&
    request.value.status === "In progress",
);

// Steps that need nothing but a click, and those that open the dialog.
const DIRECT: RequestAction[] = ["locate"];
const LABELLED = computed(() =>
  (request.value?.actions ?? []).map((action) => ({
    action,
    label: k(`actions.${action}.button`),
    danger: action === "reject" || (action === "execute" && erasure.value),
  })),
);

const dialog = ref<DialogAction>();
const dialogRecord = ref<RecordOut>();
const running = ref<string>();

function updated(value: RequestOut, summary?: string): void {
  request.value = value;
  if (summary) showToast({ severity: "success", summary });
}

async function run(action: RequestAction): Promise<void> {
  if (!request.value) return;
  if (!DIRECT.includes(action)) {
    dialog.value = action;
    return;
  }
  running.value = action;
  try {
    updated(await act(action, { name: request.value.name }), k(`actions.${action}.done`));
  } catch {
    showToast({ severity: "danger", summary: k("action_failed") });
  } finally {
    running.value = undefined;
  }
}

function done(value: RequestOut): void {
  const action = dialog.value;
  dialog.value = undefined;
  dialogRecord.value = undefined;
  updated(value, action ? k(`actions.${action}.done`) : undefined);
}

function exempt(record: RecordOut): void {
  dialogRecord.value = record;
  dialog.value = "set_exemption";
}

async function rectified(record: RecordOut): Promise<void> {
  if (!request.value) return;
  running.value = record.row;
  try {
    updated(
      await act("mark_rectified", { name: request.value.name, row: record.row }),
      k("rectified_done"),
    );
  } catch {
    showToast({ severity: "danger", summary: k("action_failed") });
  } finally {
    running.value = undefined;
  }
}

async function chooseFile(row: string, erase: boolean): Promise<void> {
  if (!request.value) return;
  updated(await act("choose_file", { name: request.value.name, row, erase }));
}

async function download(): Promise<void> {
  if (!request.value) return;
  try {
    const link = await exportLink(request.value.name);
    window.location.assign(link.url);
  } catch {
    showToast({ severity: "danger", summary: k("download_failed") });
  }
}

// The officer's working notes: what was asked, where else was looked, how to reply.
const notes = ref({ details: "", manual_search: "", requester_email: "" });
const notesOpen = ref(false);
function editNotes(): void {
  const value = request.value;
  if (!value) return;
  notes.value = {
    details: value.details ?? "",
    manual_search: value.manual_search ?? "",
    requester_email: value.requester_email ?? "",
  };
  notesOpen.value = true;
}
const { pending, message, errors, save } = useSaveForm();
async function saveNotes(): Promise<void> {
  if (!request.value) return;
  let saved: RequestOut | undefined;
  const name = request.value.name;
  const ok = await save(async () => {
    saved = await act("update_notes", { name, ...notes.value });
  });
  if (ok && saved) {
    notesOpen.value = false;
    updated(saved, t("tcf_governance.common.saved", { name }));
  }
}

const events = computed<TimelineEvent[]>(() =>
  (request.value?.events ?? []).map((event, index) => ({
    key: index,
    title: texts.event(event.event),
    date: when(event.on),
    subtitle: [event.by_user, event.note].filter(Boolean).join(" · ") || undefined,
    state: "done",
  })),
);

const deadline = computed(() => {
  const value = request.value;
  if (!value?.due_on) return "—";
  const due = when(value.due_on);
  if (!open.value || value.days_left === null || value.days_left === undefined) return due;
  if (value.paused_since) return k("deadline_paused", { due });
  return value.overdue
    ? k("deadline_overdue", { due, days: -value.days_left })
    : k("deadline_left", { due, days: value.days_left });
});

const subject = computed(() => {
  const value = request.value;
  if (!value) return "";
  if (value.subject_kind === "none") return k("kinds.none");
  return value.user ?? value.party ?? "—";
});
</script>

<template>
  <section class="request-view">
    <Button
      class="request-back"
      :label="k('back')"
      icon="arrow_back"
      severity="secondary"
      fill="text"
      @click="router.push({ name: REQUESTS_ROUTE })"
    />
    <Message v-if="failed" severity="danger" :text="k('not_found')" />
    <template v-if="request">
      <PageHeader :title="`${request.name} · ${texts.type(request.request_type)}`">
        <template v-if="LABELLED.length" #actions>
          <Button
            v-for="item in LABELLED"
            :key="item.action"
            :label="item.label"
            :loading="running === item.action"
            :severity="item.danger ? 'danger' : 'secondary'"
            fill="outlined"
            @click="run(item.action)"
          />
        </template>
      </PageHeader>
      <Stack gap="5">
        <Message v-if="request.masked" severity="info" :text="k('masked')" />
        <Message v-if="request.overdue && open" severity="danger" :text="k('overdue_message')" />
        <Message v-if="request.restricted" severity="warning" :text="k('restricted_message')" />

        <dl class="request-facts">
          <dt>{{ k("fields.status") }}</dt>
          <dd>
            <StatusIndicator :value="request.status" :rules="texts.statusRules" template="tag" />
          </dd>
          <dt>{{ k("fields.deadline") }}</dt>
          <dd>
            {{ deadline }}
            <Tag v-if="request.extended" :label="k('extended')" fill="warning" />
          </dd>
          <template v-if="request.extension_reason">
            <dt>{{ k("fields.extension_reason") }}</dt>
            <dd>{{ request.extension_reason }}</dd>
          </template>
          <dt>{{ k("fields.channel") }}</dt>
          <dd>{{ texts.channel(request.channel) }}</dd>
          <dt>{{ k("fields.received_on") }}</dt>
          <dd>{{ when(request.received_on) }}</dd>
          <dt>{{ k("fields.subject") }}</dt>
          <dd>{{ request.masked ? k("hidden") : subject }}</dd>
          <template v-if="!request.masked">
            <dt>{{ k("fields.requester_name") }}</dt>
            <dd>{{ request.requester_name }}</dd>
            <dt>{{ k("fields.requester_email") }}</dt>
            <dd>{{ request.requester_email || "—" }}</dd>
            <template v-if="request.on_behalf">
              <dt>{{ k("fields.representative_name") }}</dt>
              <dd>{{ request.representative_name }}</dd>
              <dt>{{ k("fields.authority_evidence") }}</dt>
              <dd>{{ request.authority_evidence }}</dd>
            </template>
          </template>
          <dt>{{ k("fields.identity") }}</dt>
          <dd>
            {{
              request.identity_verified_on
                ? `${texts.identity(request.identity_method)} · ${when(request.identity_verified_on)}`
                : k("not_verified")
            }}
          </dd>
          <template v-if="request.identity_note && !request.masked">
            <dt>{{ k("fields.identity_note") }}</dt>
            <dd>{{ request.identity_note }}</dd>
          </template>
          <template v-if="request.handler">
            <dt>{{ k("fields.handler") }}</dt>
            <dd>{{ request.handler }}</dd>
          </template>
          <template v-if="request.restriction">
            <dt>{{ k("fields.restriction") }}</dt>
            <dd>{{ request.restriction }}</dd>
          </template>
          <template v-if="request.duplicate_of || request.excessive">
            <dt>{{ k("fields.rejection") }}</dt>
            <dd>
              {{
                [
                  request.duplicate_of ? k("duplicate_of", { name: request.duplicate_of }) : "",
                  request.excessive ? k("fields.excessive") : "",
                ]
                  .filter(Boolean)
                  .join(" · ")
              }}
            </dd>
          </template>
          <template v-if="request.response_sent_on">
            <dt>{{ k("fields.response") }}</dt>
            <dd>
              {{ `${texts.channel(request.response_channel)} · ${when(request.response_sent_on)}` }}
            </dd>
          </template>
          <template v-if="request.response_summary && !request.masked">
            <dt>{{ k("fields.response_summary") }}</dt>
            <dd>{{ request.response_summary }}</dd>
          </template>
          <template v-if="request.recipients_note && !request.masked">
            <dt>{{ k("fields.recipients_note") }}</dt>
            <dd>{{ request.recipients_note }}</dd>
          </template>
          <template v-if="request.closed_on">
            <dt>{{ k("fields.closed_on") }}</dt>
            <dd>{{ when(request.closed_on) }}</dd>
          </template>
          <template v-if="request.close_reason && !request.masked">
            <dt>{{ k("fields.close_reason") }}</dt>
            <dd>{{ request.close_reason }}</dd>
          </template>
        </dl>

        <section v-if="!request.masked" class="request-section">
          <header class="request-section-head">
            <h2 class="request-section-title">{{ k("notes") }}</h2>
            <Button
              v-if="handles && open && !notesOpen"
              :label="t('tcf_governance.common.edit')"
              icon="edit"
              severity="secondary"
              fill="text"
              @click="editNotes"
            />
          </header>
          <Form v-if="notesOpen" :errors="errors" :message="message" fluid @submit="saveNotes">
            <Stack gap="4">
              <FormField :label="k('fields.details')" name="details" optional>
                <TextArea v-model="notes.details" />
              </FormField>
              <FormField
                :label="k('fields.manual_search')"
                :helper="k('manual_search_helper')"
                name="manual_search"
                optional
              >
                <TextArea v-model="notes.manual_search" />
              </FormField>
              <FormField :label="k('fields.requester_email')" name="requester_email" optional>
                <InputText v-model="notes.requester_email" type="email" autocomplete="off" />
              </FormField>
              <div class="request-buttons">
                <Button
                  :label="t('tcf_governance.common.save')"
                  :loading-label="t('tcf_governance.common.saving')"
                  :loading="pending"
                  type="submit"
                  severity="primary"
                  fill="solid"
                />
                <Button
                  :label="t('tcf_governance.common.cancel')"
                  severity="secondary"
                  fill="text"
                  @click="notesOpen = false"
                />
              </div>
            </Stack>
          </Form>
          <dl v-else class="request-facts">
            <dt>{{ k("fields.details") }}</dt>
            <dd>{{ request.details || "—" }}</dd>
            <dt>{{ k("fields.manual_search") }}</dt>
            <dd>{{ request.manual_search || "—" }}</dd>
          </dl>
        </section>

        <section class="request-section">
          <header class="request-section-head">
            <h2 class="request-section-title">{{ k("records") }}</h2>
            <Button
              v-if="handles && request.export_ready"
              :label="k('download')"
              icon="download"
              severity="primary"
              fill="outlined"
              @click="download"
            />
          </header>
          <p v-if="!request.records.length" class="request-empty">
            {{ request.subject_kind === "none" ? k("no_subject") : k("no_records") }}
          </p>
          <ul v-else class="request-records">
            <li v-for="record in request.records" :key="record.row" class="request-record">
              <div class="request-record-text">
                <span class="request-record-title">
                  {{ `${record.ref_doctype} · ${record.ref_name}` }}
                </span>
                <span class="request-record-meta">
                  {{
                    [record.app, record.fields.join(", "), record.outcome, record.outcome_reason]
                      .filter(Boolean)
                      .join(" · ")
                  }}
                </span>
                <span v-if="record.exemption" class="request-record-meta">
                  {{
                    k("exempt_because", {
                      exemption: texts.exemption(record.exemption),
                      note: record.exemption_note || "—",
                    })
                  }}
                </span>
                <span v-if="record.rectified_on" class="request-record-meta">
                  {{
                    k("rectified_by", {
                      user: record.rectified_by,
                      on: when(record.rectified_on),
                    })
                  }}
                </span>
              </div>
              <Button
                v-if="reviewing && erasure"
                :label="record.exemption ? k('change_exemption') : k('exempt')"
                severity="secondary"
                fill="text"
                @click="exempt(record)"
              />
              <Button
                v-if="rectifying && !record.rectified_on"
                :label="k('mark_rectified')"
                :loading="running === record.row"
                severity="secondary"
                fill="outlined"
                @click="rectified(record)"
              />
            </li>
          </ul>
        </section>

        <section v-if="request.files.length" class="request-section">
          <header class="request-section-head">
            <h2 class="request-section-title">{{ k("files") }}</h2>
          </header>
          <p v-if="erasure" class="request-empty">{{ k("files_helper") }}</p>
          <ul class="request-records">
            <li v-for="file in request.files" :key="file.row" class="request-record">
              <div class="request-record-text">
                <span class="request-record-title">{{ file.file_name || file.file }}</span>
                <span class="request-record-meta">
                  {{
                    [file.ref_doctype && `${file.ref_doctype} · ${file.ref_name}`, file.outcome]
                      .filter(Boolean)
                      .join(" · ")
                  }}
                </span>
              </div>
              <ToggleSwitch
                v-if="erasure"
                :model-value="file.erase"
                :label="k('erase_file')"
                :readonly="!reviewing"
                :save="(value: boolean) => chooseFile(file.row, value)"
              />
            </li>
          </ul>
        </section>

        <section class="request-section">
          <header class="request-section-head">
            <h2 class="request-section-title">{{ k("timeline") }}</h2>
          </header>
          <Timeline :events="events" :aria-label="k('timeline')" />
        </section>
      </Stack>
      <ActionDialog
        :request="request"
        :action="dialog"
        :record="dialogRecord"
        @done="done"
        @close="
          dialog = undefined;
          dialogRecord = undefined;
        "
      />
    </template>
  </section>
</template>

<style scoped lang="scss" src="./RequestView.scss"></style>
