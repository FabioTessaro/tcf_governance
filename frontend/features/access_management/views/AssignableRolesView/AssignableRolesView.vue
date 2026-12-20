<script setup lang="ts">
// Assignable roles (SEC-BASE-010): the roles an Access Manager may grant on
// the accounts page. A System Manager keeps the list; the roles that manage
// access are never on it. Access Managers and Auditors read it.
import { computed, onMounted, ref } from "vue";
import { useI18n } from "vue-i18n";

import { hasAnyRole } from "@sdk";
import { showToast } from "@shared/composables";
import { Message } from "@shared/components/feedback";
import { Form, FormField, Select } from "@shared/components/forms";
import { Stack } from "@shared/components/layout";
import { Button, Tag } from "@shared/components/primitives";
import { boot } from "@shared/frappe";

import { PageHeader } from "../../../../shared/components";
import { useSaveForm } from "../../../../shared/composables";
import { SYSTEM_MANAGER } from "../../../../shared/roles";
import { assignable, roleOptions, saveAssignable } from "../../api/access_management.api";

const { t } = useI18n();
const editable = hasAnyRole(boot.session?.roles ?? [], [SYSTEM_MANAGER]);

const loaded = ref(false);
const failed = ref(false);
const chosen = ref<string[]>([]);
const offered = ref<string[]>([]);
onMounted(async () => {
  try {
    const [current, options] = await Promise.all([
      assignable(),
      editable ? roleOptions() : Promise.resolve([]),
    ]);
    chosen.value = current;
    offered.value = options;
  } catch {
    failed.value = true;
  } finally {
    loaded.value = true;
  }
});
const options = computed(() =>
  [...new Set([...offered.value, ...chosen.value])]
    .sort()
    .map((role) => ({ value: role, label: role })),
);

const { pending, message, errors, save } = useSaveForm();
async function submit(): Promise<void> {
  const ok = await save(async () => {
    chosen.value = await saveAssignable(chosen.value);
  });
  if (ok)
    showToast({
      severity: "success",
      summary: t("tcf_governance.access_management.assignable.saved"),
    });
}
</script>

<template>
  <section class="assignable-roles-view">
    <PageHeader
      :title="t('tcf_governance.access_management.assignable.title')"
      :intro="t('tcf_governance.access_management.assignable.intro')"
    />
    <Message
      v-if="failed"
      severity="danger"
      :text="t('tcf_governance.access_management.assignable.load_failed')"
    />
    <Form v-else-if="editable && loaded" :errors="errors" :message="message" @submit="submit">
      <Stack gap="4" class="assignable-form">
        <FormField
          :label="t('tcf_governance.access_management.fields.roles')"
          :helper="t('tcf_governance.access_management.assignable.helper')"
          name="roles"
          optional
        >
          <Select v-model="chosen" :options="options" multiple filter="panel" />
        </FormField>
        <Button
          :label="t('tcf_governance.common.save')"
          :loading-label="t('tcf_governance.common.saving')"
          :loading="pending"
          type="submit"
          severity="primary"
          fill="solid"
        />
      </Stack>
    </Form>
    <template v-else-if="loaded">
      <p v-if="!chosen.length" class="assignable-empty">
        {{ t("tcf_governance.access_management.assignable.empty") }}
      </p>
      <ul
        v-else
        class="assignable-list"
        :aria-label="t('tcf_governance.access_management.fields.roles')"
      >
        <li v-for="role in chosen" :key="role"><Tag :label="role" /></li>
      </ul>
    </template>
  </section>
</template>

<style scoped lang="scss" src="./AssignableRolesView.scss"></style>
