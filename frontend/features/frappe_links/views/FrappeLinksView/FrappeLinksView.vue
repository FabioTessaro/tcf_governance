<script setup lang="ts">
// The framework's own settings, which stay in Desk (SYS-ACC-007): one link
// per page, each opening Desk in a new tab. System Manager only.
import { useI18n } from "vue-i18n";

import { Icon } from "@shared/components/primitives";

import { PageHeader } from "../../../../shared/components";

const { t } = useI18n();

const links = [
  { key: "system_settings", href: "/app/system-settings", icon: "settings" },
  { key: "users", href: "/app/user", icon: "group" },
  { key: "roles", href: "/app/role", icon: "badge" },
  { key: "role_permissions", href: "/app/permission-manager", icon: "rule" },
  { key: "email_accounts", href: "/app/email-account", icon: "mail" },
  { key: "scheduled_jobs", href: "/app/scheduled-job-type", icon: "schedule" },
  { key: "error_logs", href: "/app/error-log", icon: "bug_report" },
] as const;
</script>

<template>
  <section class="frappe-links-view">
    <PageHeader
      :title="t('tcf_governance.frappe_links.title')"
      :intro="t('tcf_governance.frappe_links.intro')"
    />
    <ul class="frappe-links-view-list">
      <li v-for="link in links" :key="link.key">
        <a class="frappe-links-view-link" :href="link.href" target="_blank" rel="noopener">
          <Icon :name="link.icon" />
          <span class="frappe-links-view-text">
            <span class="frappe-links-view-label">{{
              t(`tcf_governance.frappe_links.links.${link.key}.label`)
            }}</span>
            <span class="frappe-links-view-description">
              {{ t(`tcf_governance.frappe_links.links.${link.key}.description`) }}
            </span>
          </span>
          <Icon name="open_in_new" :label="t('tcf_governance.frappe_links.new_tab')" />
        </a>
      </li>
    </ul>
  </section>
</template>

<style scoped lang="scss" src="./FrappeLinksView.scss"></style>
