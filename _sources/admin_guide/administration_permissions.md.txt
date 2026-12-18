# Administration permissions

Site administration in KCWorks is an Invenio accounts **role** named
`administration`. Upstream Invenio checks a separate **access action** named
`administration-access`. Instance setup grants that action to the
`administration` role, so membership in the role is what operators assign to a
person.

All of the commands below are run from the KCWorks UI app container. See
[Starting an interactive shell](running_commands.md#starting-interactive-shell)
for how to open a shell session on staging or production.

## How do I assign someone admin access?

The account must already exist. On a deployed instance that usually means the
person has already signed in through Knowledge Commons at least once. Confirm
the account, then add the admin roles:

```shell
invenio kcworks-users read --email user@example.org
invenio roles add user@example.org administration
invenio roles add user@example.org administration-moderation
```

`administration` is the role required to open the administration panel and to
see administrative items in the main page nav. `administration-moderation` is
the matching moderation role created at setup.

```{note}
After `setup-services.sh` / `setup-services-production.sh`, you do **not** also
need `invenio access allow administration-access user …` (or the matching
`administration-moderation` user grant). Those scripts already run
`invenio access allow administration-access role administration` and
`invenio access allow administration-moderation role administration-moderation`.
Adding the user to the role is enough for both the permission check and the
nav.
```

Confirm the roles landed on the account:

```shell
invenio kcworks-users user-groups --email user@example.org
```

The person should then see the Administration entry in the account menu and be
able to open `/administration`.

```{important}
On a Knowledge Commons–synced account, Profiles owns the `administration` and
`administration-moderation` roles. If the Profiles user is marked
`is_superadmin`, login and user-data sync add those roles automatically. If the
user is **not** a Profiles superadmin, a CLI `roles add` can succeed and then
be removed on the next login or
[`invenio user-data users update`](user_data_management.md). For a durable
production grant, make the person a superadmin in Knowledge Commons Profiles.
Local-only accounts that are not synced from Profiles keep CLI-assigned roles.
```

To remove the roles from a local or unsynced account:

```shell
invenio roles remove user@example.org administration
invenio roles remove user@example.org administration-moderation
```

## Roles and access actions

| Name | Kind | What it does |
| ---- | ---- | ------------ |
| `administration` | accounts role | Assigned to people. The React main nav shows administrative menu items only when the signed-in user's roles include this name. |
| `administration-access` | access action | Checked by the administration panel and other admin permission gates. Setup grants this action to the `administration` role. |
| `administration-moderation` | accounts role **and** access action | Moderation counterpart. Setup creates the role and grants the action to that role. |
| `superuser-access` | access action | Setup also grants this action to `administration` and `administration-moderation`. Invenio treats that action as allowed for permission checks. |
| `admin-moderator` | accounts role | Receives first-upload / first-publish moderation email. Distinct from `administration-moderation`. See [Content Moderation](moderation.md). |

`invenio access allow <action> user <email>` grants the action directly to one
account. That can satisfy `administration-access` checks without putting
`administration` on the user. The main nav still looks for the role name, so a
user-only action grant can leave the administrative menu items hidden.

Local install follows the same role assignment in
[Create your own admin user](../setup/installation.md).
