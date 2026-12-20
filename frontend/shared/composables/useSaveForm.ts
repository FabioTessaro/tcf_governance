// Saving a form over a portal API: the server's field errors become
// translated errors by field name, any other failure one message above the
// fields (FE-CLI-002, 003); never a toast. CONFLICT, when given, words
// core.conflict for this form ("This code is already in use").
//
// TODO(core): core's auth views have the same logic in a private
// useAuthForm; a candidate for core's shared composables (flagged in the
// phase 1 pull request).
import { ref } from "vue";
import { useI18n } from "vue-i18n";

import { AppError, NetworkError, errorKey } from "@shared/frappe";
import { defaultLanguage } from "@shared/i18n";

/** Translated errors by field name. */
export type FieldErrors = Record<string, string>;

export interface SaveFormOptions {
  /** The form's own words for core.conflict. */
  conflict?: string;
}

export function useSaveForm(options: SaveFormOptions = {}) {
  const { t, te } = useI18n();
  const pending = ref(false);
  const message = ref<string>();
  const errors = ref<FieldErrors>({});

  const translate = (code: string, params: Record<string, unknown>) =>
    t(
      errorKey(code, (key) => te(key) || te(key, defaultLanguage)),
      params,
    );

  function reset(): void {
    message.value = undefined;
    errors.value = {};
  }

  /** Run SEND; true when the server accepted it. */
  async function save(send: () => Promise<unknown>): Promise<boolean> {
    reset();
    pending.value = true;
    try {
      await send();
      return true;
    } catch (error) {
      if (error instanceof NetworkError) message.value = t("common.shell.network");
      else if (error instanceof AppError) {
        errors.value = Object.fromEntries(
          error.fields.map((field) => [field.field, translate(field.code, field.params)]),
        );
        if (!error.fields.length)
          message.value =
            error.code === "core.conflict" && options.conflict
              ? options.conflict
              : translate(error.code, error.params);
      } else throw error;
      return false;
    } finally {
      pending.value = false;
    }
  }

  return { pending, message, errors, save, reset };
}
