<script setup lang="ts">
// One account (SEC-BASE-010): who it is, its parties and last sign-in; an
// Access Manager turns it on or off, grants or takes back the assignable
// roles (its other roles stay as they are) and sends a set-password link.
// An account the Access Manager may not change opens read-only, saying why.
import { computed, ref } from "vue";
import { useI18n } from "vue-i18n";

import { showToast } from "@shared/composables";
import { Message } from "@shared/components/feedback";
import { Form, FormField, Select, ToggleSwitch } from "@shared/components/forms";
import { Stack } from "@shared/components/layout";
import { Button, Tag } from "@shared/components/primitives";

import { useSaveForm } from "../../../../shared/composables";
import { formatTimestamp } from "../../../../shared/utils";
import { sendLink, setEnabled, setRoles } from "../../api/access_management.api";
import type { AccountOut } from "../../api/access_management.api.types";

const props = defineProps<{
  account: AccountOut;
  /** The reader may change accounts (Access Manager, System Manager). */
  editable: boolean;
  /** The roles this page grants. */
  assignable: readonly string[];
}>();
const emit = defineEmits<{ changed: [account: AccountOut] }>();

const { t, locale } = useI18n();
const changeable = computed(() => props.editable && props.account.manageable);

const granted = ref(props.account.roles.filter((role) => props.assignable.includes(role)));
const others = computed(() =>
  props.account.roles.filter((role) => !props.assignable.includes(role)),
);
const roleOptions = computed(() => props.assignable.map((role) => ({ value: role, label: role })));

const when = (value?: string | null) =>
  value ? formatTimestamp(value, locale.value) : t("tcf_governance.access_management.never");

async function toggle(value: boolean): Promise<void> {
  emit("changed", await setEnabled(props.account.user, value));
}

const { pending, message, errors, save } = useSaveForm();
async function submit(): Promise<void> {
  let saved: AccountOut | undefined;
  const ok = await save(async () => {
    saved = await setRoles(props.account.user, granted.value);
  });
  if (ok && saved) {
    showToast({
      severity: "success",
      summary: t("tcf_governance.access_management.accounts.roles_saved"),
    });
    emit("changed", saved);
  }
}

const sending = ref(false);
async function link(): Promise<void> {
  sending.value = true;
  try {
    await sendLink(props.account.user);
    showToast({
      severity: "success",
      summary: t("tcf_governance.access_management.accounts.link_sent"),
    });
  } catch {
    showToast({
      severity: "danger",
      summary: t("tcf_governance.access_management.accounts.link_failed"),
    });
  } finally {
    sending.value = false;
  }
}
</script>

<template>
  <Stack gap="5" class="account-detail">
    <Message
      v-if="editable && !account.manageable"
      severity="info"
      :text="t('tcf_governance.access_management.accounts.not_manageable')"
    />
    <dl class="account-facts">
      <dt>{{ t("tcf_governance.access_management.fields.user") }}</dt>
      <dd>{{ account.user }}</dd>
      <dt>{{ t("tcf_governance.access_management.fields.user_type") }}</dt>
      <dd>
        {{
          account.service_account
            ? t("tcf_governance.access_management.types.service")
            : account.user_type === "System User"
              ? t("tcf_governance.access_management.types.internal")
              : t("tcf_governance.access_management.types.external")
        }}
      </dd>
      <template v-if="account.parties.length">
        <dt>{{ t("tcf_governance.access_management.fields.parties") }}</dt>
        <dd>{{ account.parties.join(", ") }}</dd>
      </template>
      <dt>{{ t("tcf_governance.access_management.fields.last_login") }}</dt>
      <dd>{{ when(account.last_login) }}</dd>
    </dl>
    <ToggleSwitch
      :model-value="account.enabled"
      :label="t('tcf_governance.access_management.fields.enabled')"
      :description="t('tcf_governance.access_management.enabled_help')"
      :readonly="!changeable"
      :save="toggle"
    />
    <Form :errors="errors" :message="message" fluid @submit="submit">
      <Stack gap="4">
        <FormField
          :label="t('tcf_governance.access_management.fields.roles')"
          :helper="t('tcf_governance.access_management.roles_helper')"
          name="roles"
          optional
          :readonly="!changeable"
        >
          <Select v-model="granted" :options="roleOptions" multiple />
        </FormField>
        <div v-if="others.length" class="account-other-roles">
          <span class="account-other-label">
            {{ t("tcf_governance.access_management.other_roles") }}
          </span>
          <span class="account-other-tags">
            <Tag v-for="role in others" :key="role" :label="role" />
          </span>
        </div>
        <Button
          v-if="changeable"
          :label="t('tcf_governance.access_management.accounts.save_roles')"
          :loading-label="t('tcf_governance.common.saving')"
          :loading="pending"
          type="submit"
          severity="primary"
          fill="solid"
        />
      </Stack>
    </Form>
    <Button
      v-if="changeable && account.enabled && !account.service_account"
      :label="t('tcf_governance.access_management.accounts.send_link')"
      :loading-label="t('tcf_governance.access_management.accounts.sending')"
      :loading="sending"
      icon="mail"
      severity="secondary"
      fill="outlined"
      @click="link"
    />
  </Stack>
</template>

<style scoped lang="scss" src="./AccountDetail.scss"></style>
