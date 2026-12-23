// How a request's values read (SEC-PRIV-004): its status as a tone and a
// translated label, and its type, channel and timeline events in words. The
// server's values are English; unknown ones show as they are.
import { useI18n } from "vue-i18n";

import type { StatusRule, StatusTone } from "@shared/components/data";

const TONES: Record<string, StatusTone> = {
  Received: "info",
  "Verifying identity": "info",
  "Awaiting requester": "warning",
  "In review": "info",
  "In progress": "info",
  "Response sent": "success",
  Closed: "neutral",
  Rejected: "danger",
  Withdrawn: "neutral",
};

export function useRequestTexts() {
  const { t, te } = useI18n();
  const word = (group: string, value: string | null | undefined): string => {
    if (!value) return "";
    const key = `tcf_governance.data_subject_requests.${group}.${value}`;
    return te(key) || te(key, "en") ? t(key) : value;
  };

  const statusRules: StatusRule[] = [
    ...Object.entries(TONES).map(([value, tone]) => ({
      when: value,
      label: word("statuses", value),
      tone,
    })),
    { when: "otherwise", label: "", tone: "neutral" },
  ];

  return {
    statusRules,
    status: (value: string) => word("statuses", value),
    type: (value: string) => word("types", value),
    channel: (value: string | null | undefined) => word("channels", value),
    event: (value: string) => word("events", value),
    identity: (value: string | null | undefined) => word("identity_methods", value),
    exemption: (value: string | null | undefined) => word("exemptions", value),
  };
}
