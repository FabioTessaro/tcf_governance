// GENERATED — do not edit; source: tcf_governance/access_management/errors.py, tcf_governance/integration_clients/errors.py; generator: tcf_core.sdk.errors_export

import type { Messages } from "@shared/i18n";

/** The `errors.*` messages per language, keyed by error code (FE-I18N-006). */
export const errorMessages: Record<string, Messages> = {
  de: {
    errors: {
      tcf_governance: {
        access: {
          account_exists:
            "Ein Konto mit dieser E-Mail-Adresse existiert bereits.",
          own_account: "Sie können Ihr eigenes Konto hier nicht ändern.",
          protected_account: "Nur ein System Manager kann dieses Konto ändern.",
          role_never_assignable:
            "{role} kann nicht über das Portal zugewiesen werden.",
          role_not_assignable:
            "{role} ist keine Rolle, die Sie hier zuweisen können.",
        },
        integrations: {
          client_exists: "Ein Client mit diesem Namen existiert bereits.",
          party_fixed:
            "Die Partei eines Clients kann nicht geändert werden: Legen Sie einen neuen Client an.",
        },
      },
    },
  },
  en: {
    errors: {
      tcf_governance: {
        access: {
          account_exists: "An account with this email address already exists.",
          own_account: "You cannot change your own account here.",
          protected_account: "Only a System Manager can change this account.",
          role_never_assignable: "{role} cannot be assigned from the portal.",
          role_not_assignable: "{role} is not a role you can assign here.",
        },
        integrations: {
          client_exists: "A client with this name already exists.",
          party_fixed: "A client's party cannot change: create a new client.",
        },
      },
    },
  },
  es: {
    errors: {
      tcf_governance: {
        access: {
          account_exists:
            "Ya existe una cuenta con esta dirección de correo electrónico.",
          own_account: "No puede cambiar su propia cuenta aquí.",
          protected_account:
            "Solo un System Manager puede cambiar esta cuenta.",
          role_never_assignable: "{role} no se puede asignar desde el portal.",
          role_not_assignable: "{role} no es un rol que pueda asignar aquí.",
        },
        integrations: {
          client_exists: "Ya existe un cliente con este nombre.",
          party_fixed:
            "La parte de un cliente no puede cambiar: cree un cliente nuevo.",
        },
      },
    },
  },
  fr: {
    errors: {
      tcf_governance: {
        access: {
          account_exists: "Un compte avec cette adresse e-mail existe déjà.",
          own_account: "Vous ne pouvez pas modifier votre propre compte ici.",
          protected_account: "Seul un System Manager peut modifier ce compte.",
          role_never_assignable:
            "{role} ne peut pas être attribué depuis le portail.",
          role_not_assignable:
            "{role} n'est pas un rôle que vous pouvez attribuer ici.",
        },
        integrations: {
          client_exists: "Un client portant ce nom existe déjà.",
          party_fixed:
            "La partie d'un client ne peut pas changer : créez un nouveau client.",
        },
      },
    },
  },
  it: {
    errors: {
      tcf_governance: {
        access: {
          account_exists: "Esiste già un account con questo indirizzo email.",
          own_account: "Non puoi modificare il tuo account qui.",
          protected_account:
            "Solo un System Manager può modificare questo account.",
          role_never_assignable: "{role} non può essere assegnato dal portale.",
          role_not_assignable: "{role} non è un ruolo che puoi assegnare qui.",
        },
        integrations: {
          client_exists: "Esiste già un client con questo nome.",
          party_fixed:
            "La parte di un client non può cambiare: crea un nuovo client.",
        },
      },
    },
  },
  ja: {
    errors: {
      tcf_governance: {
        access: {
          account_exists: "このメールアドレスのアカウントは既に存在します。",
          own_account: "ここでは自分のアカウントを変更できません。",
          protected_account:
            "このアカウントを変更できるのは System Manager のみです。",
          role_never_assignable: "{role} はポータルから割り当てできません。",
          role_not_assignable:
            "{role} はここで割り当てられるロールではありません。",
        },
        integrations: {
          client_exists: "この名前のクライアントは既に存在します。",
          party_fixed:
            "クライアントの取引先は変更できません。新しいクライアントを作成してください。",
        },
      },
    },
  },
  zh: {
    errors: {
      tcf_governance: {
        access: {
          account_exists: "使用此电子邮件地址的账户已存在。",
          own_account: "您不能在此更改自己的账户。",
          protected_account: "只有 System Manager 可以更改此账户。",
          role_never_assignable: "{role} 无法从门户分配。",
          role_not_assignable: "{role} 不是您可以在此分配的角色。",
        },
        integrations: {
          client_exists: "已存在同名客户端。",
          party_fixed: "客户端的参与方无法更改：请创建新的客户端。",
        },
      },
    },
  },
};
