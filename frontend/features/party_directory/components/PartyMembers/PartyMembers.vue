<script setup lang="ts">
// A party's members (DOM-PTY-003): the external accounts that act for it, with
// their role and period. A Party Manager adds one (existing or invited) and
// ends a membership after a confirmation; the record stays. Emits `changed`
// with the party.
import { computed, ref } from "vue";
import { useI18n } from "vue-i18n";

import { showToast } from "@shared/composables";
import { ConfirmDialog } from "@shared/components/overlays";
import { Button, Tag } from "@shared/components/primitives";
import { formatDate } from "@shared/utils";

import { endMember } from "../../api/party_directory.api";
import type { MemberOut, PartyOut } from "../../api/party_directory.api.types";
import MemberForm from "../MemberForm/MemberForm.vue";

const props = defineProps<{ party: PartyOut; editable: boolean }>();
const emit = defineEmits<{ changed: [party: PartyOut] }>();

const { t, locale } = useI18n();
const date = (value?: string | null) => (value ? formatDate(value, locale.value) : "…");

const adding = ref(false);
function added(party: PartyOut): void {
  adding.value = false;
  showToast({ severity: "success", summary: t("tcf_governance.party_directory.members.added") });
  emit("changed", party);
}

const ending = ref<MemberOut>();
const confirmOpen = computed({
  get: () => ending.value !== undefined,
  set: (value) => {
    if (!value) ending.value = undefined;
  },
});
async function confirmEnd(): Promise<void> {
  const member = ending.value;
  ending.value = undefined;
  if (!member) return;
  try {
    emit("changed", await endMember(member.name));
    showToast({ severity: "success", summary: t("tcf_governance.party_directory.members.ended") });
  } catch {
    showToast({
      severity: "danger",
      summary: t("tcf_governance.party_directory.members.end_failed"),
    });
  }
}
</script>

<template>
  <section class="party-members" :aria-labelledby="`members-${props.party.name}`">
    <h3 :id="`members-${props.party.name}`" class="party-members-title">
      {{ t("tcf_governance.party_directory.members.title") }}
    </h3>
    <p v-if="!party.members.length" class="party-members-empty">
      {{ t("tcf_governance.party_directory.members.empty") }}
    </p>
    <ul v-else class="party-members-list">
      <li v-for="member in party.members" :key="member.name" class="party-member">
        <span class="party-member-who">
          <span class="party-member-name">{{ member.full_name || member.user }}</span>
          <span class="party-member-meta">
            {{ member.user
            }}<template v-if="member.member_role"> · {{ member.member_role }}</template>
          </span>
          <span class="party-member-meta">
            {{ date(member.valid_from) }} – {{ date(member.valid_to) }}
          </span>
        </span>
        <span class="party-member-tags">
          <Tag
            v-if="member.is_primary"
            :label="t('tcf_governance.party_directory.fields.is_primary')"
          />
          <Tag
            :label="
              member.active
                ? t('tcf_governance.common.active')
                : t('tcf_governance.common.inactive')
            "
            :fill="member.active ? 'success' : 'neutral'"
          />
        </span>
        <Button
          v-if="editable && member.active"
          :label="
            t('tcf_governance.party_directory.members.end_for', {
              user: member.full_name || member.user,
            })
          "
          icon="link_off"
          icon-only
          severity="danger"
          fill="text"
          @click="ending = member"
        />
      </li>
    </ul>
    <template v-if="editable">
      <MemberForm v-if="adding" :party="party.name" @saved="added" />
      <Button
        v-else
        :label="t('tcf_governance.party_directory.members.add')"
        icon="person_add"
        severity="secondary"
        fill="outlined"
        @click="adding = true"
      />
    </template>
    <ConfirmDialog
      v-model:open="confirmOpen"
      :title="t('tcf_governance.party_directory.members.end_title')"
      :message="
        t('tcf_governance.party_directory.members.end_message', {
          user: ending?.full_name || ending?.user,
          party: party.party_name,
        })
      "
      :confirm-label="t('tcf_governance.party_directory.members.end')"
      tone="danger"
      @confirm="confirmEnd"
    />
  </section>
</template>

<style scoped lang="scss" src="./PartyMembers.scss"></style>
