// GENERATED — do not edit; source: tcf_governance/access_management/errors.py, tcf_governance/data_subject_requests/errors.py, tcf_governance/integration_clients/errors.py, tcf_governance/records_management/errors.py; generator: tcf_core.sdk.errors_export

import type { Messages } from "@shared/i18n";

/** The `errors.*` messages per language, keyed by error code (FE-I18N-006). */
export const errorMessages: Record<string, Messages> = {
  de: {
    errors: {
      tcf_governance: {
        access: {
          account_exists: "Ein Konto mit dieser E-Mail-Adresse existiert bereits.",
          own_account: "Sie können Ihr eigenes Konto hier nicht ändern.",
          protected_account: "Nur ein System Manager kann dieses Konto ändern.",
          role_never_assignable: "{role} kann nicht über das Portal zugewiesen werden.",
          role_not_assignable: "{role} ist keine Rolle, die Sie hier zuweisen können.",
        },
        integrations: {
          client_exists: "Ein Client mit diesem Namen existiert bereits.",
          party_fixed:
            "Die Partei eines Clients kann nicht geändert werden: Legen Sie einen neuen Client an.",
        },
        privacy: {
          already_extended: "Diese Anfrage wurde bereits verlängert.",
          already_open: "Sie haben bereits eine offene Anfrage dieser Art.",
          extension_too_late:
            "Eine Anfrage kann nur innerhalb des ersten Monats nach Eingang verlängert werden.",
          no_subject: "Diese Person hat weder Konto noch Partei: Suchen Sie ihre Daten von Hand.",
          not_a_person: "Diese Partei ist eine Organisation: Datenschutzrechte haben nur Personen.",
          not_exported: "Der Export ist noch nicht fertig.",
          not_restricted: "Die Verarbeitung der Daten dieser Person ist nicht eingeschränkt.",
          own_request:
            "Dies ist Ihre eigene Anfrage: Ein anderer Datenschutzbeauftragter bearbeitet sie.",
          recipients_required:
            "Geben Sie an, wer die Daten erhalten hat und informiert wurde, oder dass niemand sie erhalten hat.",
          representative_evidence:
            "Nennen Sie den Vertreter und was belegt, dass er für die Person handeln darf.",
          requester_not_told:
            "Der Antragsteller hat keine E-Mail-Adresse: Informieren Sie ihn auf anderem Weg und geben Sie an, wann.",
          subject_required:
            "Geben Sie an, wessen Daten es sind: ein Konto oder eine Partei, oder suchen Sie von Hand.",
          wrong_status: "Im aktuellen Status ist das für diese Anfrage nicht möglich.",
        },
        records: {
          class_exists: "Eine Aufbewahrungsklasse mit diesem Code gibt es bereits.",
          class_in_use:
            "Diese Aufbewahrungsklasse wird von Doctypes, Dateirichtlinien oder Sperren verwendet.",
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
        privacy: {
          already_extended: "This request has already been extended.",
          already_open: "You already have an open request of this kind.",
          extension_too_late:
            "A request can only be extended within the first month after it was received.",
          no_subject: "This person has no account or party: search their data by hand.",
          not_a_person: "This party is an organisation: data protection rights belong to people.",
          not_exported: "The export is not ready yet.",
          not_restricted: "Processing of this person's data is not restricted.",
          own_request: "This is your own request: another Data Protection Officer handles it.",
          recipients_required: "Say who received the data and was told, or that nobody did.",
          representative_evidence:
            "Name the representative and say what proves they may act for the person.",
          requester_not_told:
            "The requester has no e-mail address: tell them by other means and say when.",
          subject_required: "Say whose data this is: an account or a party, or search by hand.",
          wrong_status: "This request cannot do that in its current status.",
        },
        records: {
          class_exists: "A retention class with this code already exists.",
          class_in_use: "This retention class is in use by doctypes, file policies or holds.",
        },
      },
    },
  },
  es: {
    errors: {
      tcf_governance: {
        access: {
          account_exists: "Ya existe una cuenta con esta dirección de correo electrónico.",
          own_account: "No puede cambiar su propia cuenta aquí.",
          protected_account: "Solo un System Manager puede cambiar esta cuenta.",
          role_never_assignable: "{role} no se puede asignar desde el portal.",
          role_not_assignable: "{role} no es un rol que pueda asignar aquí.",
        },
        integrations: {
          client_exists: "Ya existe un cliente con este nombre.",
          party_fixed: "La parte de un cliente no puede cambiar: cree un cliente nuevo.",
        },
        privacy: {
          already_extended: "Esta solicitud ya se ha prorrogado.",
          already_open: "Ya tiene una solicitud abierta de este tipo.",
          extension_too_late:
            "Una solicitud solo se puede prorrogar durante el primer mes desde su recepción.",
          no_subject: "Esta persona no tiene cuenta ni parte: busque sus datos a mano.",
          not_a_person:
            "Esta parte es una organización: los derechos de protección de datos corresponden a las personas.",
          not_exported: "La exportación aún no está lista.",
          not_restricted: "El tratamiento de los datos de esta persona no está limitado.",
          own_request:
            "Esta es su propia solicitud: la gestiona otro delegado de protección de datos.",
          recipients_required:
            "Indique quién recibió los datos y fue informado, o que nadie los recibió.",
          representative_evidence:
            "Indique el representante y qué prueba que puede actuar en nombre de la persona.",
          requester_not_told:
            "El solicitante no tiene dirección de correo: infórmele por otros medios e indique cuándo.",
          subject_required:
            "Indique de quién son los datos: una cuenta o una parte, o busque a mano.",
          wrong_status: "Esta solicitud no lo permite en su estado actual.",
        },
        records: {
          class_exists: "Ya existe una clase de conservación con este código.",
          class_in_use:
            "Esta clase de conservación la usan doctypes, políticas de archivos o retenciones.",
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
          role_never_assignable: "{role} ne peut pas être attribué depuis le portail.",
          role_not_assignable: "{role} n'est pas un rôle que vous pouvez attribuer ici.",
        },
        integrations: {
          client_exists: "Un client portant ce nom existe déjà.",
          party_fixed: "La partie d'un client ne peut pas changer : créez un nouveau client.",
        },
        privacy: {
          already_extended: "Cette demande a déjà été prolongée.",
          already_open: "Vous avez déjà une demande ouverte de ce type.",
          extension_too_late:
            "Une demande ne peut être prolongée que dans le premier mois suivant sa réception.",
          no_subject: "Cette personne n'a ni compte ni partie : recherchez ses données à la main.",
          not_a_person:
            "Cette partie est une organisation : les droits sur les données personnelles appartiennent aux personnes.",
          not_exported: "L'export n'est pas encore prêt.",
          not_restricted: "Le traitement des données de cette personne n'est pas limité.",
          own_request:
            "C'est votre propre demande : un autre délégué à la protection des données la traite.",
          recipients_required:
            "Indiquez qui a reçu les données et a été informé, ou que personne ne les a reçues.",
          representative_evidence:
            "Nommez le représentant et indiquez ce qui prouve qu'il peut agir pour la personne.",
          requester_not_told:
            "Le demandeur n'a pas d'adresse e-mail : informez-le par un autre moyen et indiquez quand.",
          subject_required:
            "Indiquez à qui sont ces données : un compte ou une partie, ou recherchez à la main.",
          wrong_status: "Cette demande ne le permet pas dans son statut actuel.",
        },
        records: {
          class_exists: "Une classe de conservation avec ce code existe déjà.",
          class_in_use:
            "Cette classe de conservation est utilisée par des doctypes, des règles de fichiers ou des gels.",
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
          protected_account: "Solo un System Manager può modificare questo account.",
          role_never_assignable: "{role} non può essere assegnato dal portale.",
          role_not_assignable: "{role} non è un ruolo che puoi assegnare qui.",
        },
        integrations: {
          client_exists: "Esiste già un client con questo nome.",
          party_fixed: "La parte di un client non può cambiare: crea un nuovo client.",
        },
        privacy: {
          already_extended: "Questa richiesta è già stata prorogata.",
          already_open: "Hai già una richiesta aperta di questo tipo.",
          extension_too_late:
            "Una richiesta può essere prorogata solo entro il primo mese dalla ricezione.",
          no_subject:
            "Questa persona non ha un account né un soggetto: cerca i suoi dati manualmente.",
          not_a_person:
            "Questo soggetto è un'organizzazione: i diritti sulla protezione dei dati spettano alle persone.",
          not_exported: "L'esportazione non è ancora pronta.",
          not_restricted: "Il trattamento dei dati di questa persona non è limitato.",
          own_request:
            "Questa è una tua richiesta: la gestisce un altro responsabile della protezione dei dati.",
          recipients_required:
            "Indica chi ha ricevuto i dati ed è stato informato, oppure che nessuno li ha ricevuti.",
          representative_evidence:
            "Indica il rappresentante e cosa dimostra che può agire per la persona.",
          requester_not_told:
            "Il richiedente non ha un indirizzo e-mail: informalo con altri mezzi e indica quando.",
          subject_required:
            "Indica di chi sono i dati: un account o un soggetto, oppure cerca manualmente.",
          wrong_status: "Questa richiesta non lo consente nel suo stato attuale.",
        },
        records: {
          class_exists: "Esiste già una classe di conservazione con questo codice.",
          class_in_use:
            "Questa classe di conservazione è usata da doctype, criteri dei file o blocchi.",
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
          protected_account: "このアカウントを変更できるのは System Manager のみです。",
          role_never_assignable: "{role} はポータルから割り当てできません。",
          role_not_assignable: "{role} はここで割り当てられるロールではありません。",
        },
        integrations: {
          client_exists: "この名前のクライアントは既に存在します。",
          party_fixed:
            "クライアントの取引先は変更できません。新しいクライアントを作成してください。",
        },
        privacy: {
          already_extended: "この請求はすでに延長されています。",
          already_open: "この種類の未完了の請求がすでにあります。",
          extension_too_late: "請求の延長は受領から1か月以内に限られます。",
          no_subject:
            "この人物にはアカウントも取引先もありません。データを手作業で検索してください。",
          not_a_person: "この取引先は組織です。データ保護の権利は個人に属します。",
          not_exported: "エクスポートはまだ準備できていません。",
          not_restricted: "この人物のデータの処理は制限されていません。",
          own_request: "これはあなた自身の請求です。別のデータ保護責任者が対応します。",
          recipients_required:
            "データを受け取り通知を受けた相手、または該当者がいないことを記入してください。",
          representative_evidence:
            "代理人の名前と、本人のために行動できることを示す根拠を記入してください。",
          requester_not_told:
            "請求者にはメールアドレスがありません。別の方法で伝え、その日時を記入してください。",
          subject_required:
            "誰のデータかを指定してください。アカウントまたは取引先、もしくは手作業で検索します。",
          wrong_status: "現在のステータスでは、この請求に対してその操作はできません。",
        },
        records: {
          class_exists: "このコードの保存クラスはすでに存在します。",
          class_in_use:
            "この保存クラスは、doctype、ファイルポリシー、または保全で使用されています。",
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
        privacy: {
          already_extended: "此请求已延期过。",
          already_open: "您已有一个同类的未结请求。",
          extension_too_late: "请求只能在收到后的第一个月内延期。",
          no_subject: "此人没有账户或参与方：请手动查找其数据。",
          not_a_person: "此参与方是组织：数据保护权利属于个人。",
          not_exported: "导出尚未就绪。",
          not_restricted: "此人的数据处理未受到限制。",
          own_request: "这是您本人的请求：由另一位数据保护官处理。",
          recipients_required: "请说明谁收到了数据并已被告知，或说明没有人收到。",
          representative_evidence: "请填写代理人，并说明证明其可代表本人行事的依据。",
          requester_not_told: "请求人没有电子邮件地址：请通过其他方式告知并注明时间。",
          subject_required: "请说明这是谁的数据：账户或参与方，或手动查找。",
          wrong_status: "此请求在当前状态下无法执行该操作。",
        },
        records: {
          class_exists: "已存在使用此代码的保留类别。",
          class_in_use: "此保留类别正被文档类型、文件策略或保全使用。",
        },
      },
    },
  },
};
