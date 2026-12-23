<script setup lang="ts">
// My data (SEC-PRIV-004, GDPR Art. 12(2)): anyone signed in asks about their
// own personal data (a copy, a correction, its erasure, a pause of its
// use), follows their requests, downloads their copy once ready and
// withdraws a request still open. Signing in proves who they are.
import { computed, onMounted, reactive, ref } from "vue";
import { useI18n } from "vue-i18n";

import { showToast } from "@shared/composables";
import { StatusIndicator } from "@shared/components/data";
import { Message } from "@shared/components/feedback";
import { Form, FormField, RadioGroup, TextArea } from "@shared/components/forms";
import { Stack } from "@shared/components/layout";
import { ConfirmDialog } from "@shared/components/overlays";
import { Button } from "@shared/components/primitives";

import { PageHeader } from "../../../../shared/components";
import { useSaveForm } from "../../../../shared/composables";
import { formatTimestamp } from "../../../../shared/utils";
import {
  createMyRequest,
  myExportLink,
  myRequests,
  withdrawMyRequest,
} from "../../api/data_subject_requests.api";
import type { MyRequest, MyRequestIn } from "../../api/data_subject_requests.api.types";
import { useRequestTexts } from "../../composables/useRequestTexts";

const TYPES = [
  "Access",
  "Portability",
  "Rectification",
  "Erasure",
  "Restriction",
  "Other",
] as const;

const { t, locale } = useI18n();
const k = (key: string, values: Record<string, unknown> = {}) =>
  t(`tcf_governance.data_subject_requests.my_data.${key}`, values);
const texts = useRequestTexts();
const when = (value?: string | null) => formatTimestamp(value, locale.value);

const items = ref<MyRequest[]>([]);
const loaded = ref(false);
async function load(): Promise<void> {
  items.value = (await myRequests()).items;
  loaded.value = true;
}
onMounted(load);

const typeOptions = computed(() =>
  TYPES.map((value) => ({
    value,
    label: texts.type(value),
    description: k(`types.${value}`),
  })),
);

const asking = ref(false);
const data = reactive({ request_type: "Access" as MyRequestIn["request_type"], details: "" });
const { pending, message, errors, save } = useSaveForm();
async function submit(): Promise<void> {
  const ok = await save(async () => {
    await createMyRequest({ request_type: data.request_type, details: data.details || null });
  });
  if (!ok) return;
  asking.value = false;
  data.details = "";
  showToast({ severity: "success", summary: k("sent") });
  await load();
}

const withdrawing = ref<MyRequest>();
const confirmOpen = computed({
  get: () => withdrawing.value !== undefined,
  set: (value) => {
    if (!value) withdrawing.value = undefined;
  },
});
async function confirmWithdraw(): Promise<void> {
  const item = withdrawing.value;
  withdrawing.value = undefined;
  if (!item) return;
  try {
    items.value = (await withdrawMyRequest(item.name)).items;
    showToast({ severity: "success", summary: k("withdrawn") });
  } catch {
    showToast({ severity: "danger", summary: k("withdraw_failed") });
  }
}

async function download(item: MyRequest): Promise<void> {
  try {
    window.location.assign((await myExportLink(item.name)).url);
  } catch {
    showToast({ severity: "danger", summary: k("download_failed") });
  }
}
</script>

<template>
  <section class="my-data-view">
    <PageHeader :title="k('title')" :intro="k('intro')">
      <template v-if="!asking" #actions>
        <Button
          :label="k('new')"
          icon="add"
          severity="primary"
          fill="solid"
          @click="asking = true"
        />
      </template>
    </PageHeader>
    <Stack gap="5">
      <Form v-if="asking" :errors="errors" :message="message" fluid @submit="submit">
        <Stack gap="4">
          <FormField :label="k('what')" name="request_type" required>
            <RadioGroup v-model="data.request_type" :options="typeOptions" />
          </FormField>
          <FormField :label="k('details')" :helper="k('details_helper')" name="details" optional>
            <TextArea v-model="data.details" />
          </FormField>
          <Message severity="info" :text="k('deadline')" />
          <div class="my-data-buttons">
            <Button
              :label="k('send')"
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
              @click="asking = false"
            />
          </div>
        </Stack>
      </Form>

      <section class="my-data-section">
        <h2 class="my-data-title">{{ k("yours") }}</h2>
        <p v-if="loaded && !items.length" class="my-data-empty">{{ k("empty") }}</p>
        <ul v-else class="my-data-list">
          <li v-for="item in items" :key="item.name" class="my-data-item">
            <div class="my-data-text">
              <span class="my-data-item-title">
                {{ `${texts.type(item.request_type)} · ${item.name}` }}
              </span>
              <span class="my-data-meta">
                {{
                  [
                    k("received", { on: when(item.received_on) }),
                    item.response_sent_on
                      ? k("answered", { on: when(item.response_sent_on) })
                      : item.due_on
                        ? k("due", { on: when(item.due_on) })
                        : "",
                  ]
                    .filter(Boolean)
                    .join(" · ")
                }}
              </span>
            </div>
            <div class="my-data-actions">
              <StatusIndicator :value="item.status" :rules="texts.statusRules" template="tag" />
              <Button
                v-if="item.export_ready"
                :label="k('download')"
                icon="download"
                severity="primary"
                fill="outlined"
                @click="download(item)"
              />
              <Button
                v-if="item.can_withdraw"
                :label="k('withdraw')"
                severity="secondary"
                fill="text"
                @click="withdrawing = item"
              />
            </div>
          </li>
        </ul>
      </section>
    </Stack>
    <ConfirmDialog
      v-model:open="confirmOpen"
      :title="k('withdraw_title')"
      :message="k('withdraw_message', { name: withdrawing?.name })"
      :confirm-label="k('withdraw')"
      tone="danger"
      @confirm="confirmWithdraw"
    />
  </section>
</template>

<style scoped lang="scss" src="./MyDataView.scss"></style>
