# Administration permissions

KCWorks administrators get access through one of two routes:

- **Profiles superadmin (the normal route).** On a Knowledge Commons–synced
  account, the `administration` and `administration-moderation` roles are
  managed automatically from the user's superadmin status in KC Profiles. Login
  and user-data sync add these roles to a superadmin and remove them otherwise.
- **Local `admin` role (for a deliberate local grant).** Assign the `admin` role
  with the CLI. Profiles sync does not manage this role, so it stays in place.

All of the commands below are run from the KCWorks UI app container. See
[Starting an interactive shell](running_commands.md#starting-interactive-shell)
for how to open a shell session on staging or production.

## How do I give someone admin access?

For a Knowledge Commons account, make the person a superadmin in KC Profiles.
The roles follow on the next login, or when you run
[`invenio user-data users update`](user_data_management.md). Do not add the
`administration` or `administration-moderation` roles with the CLI for synced
accounts; sync removes them.

For a local grant, assign the `admin` role:

```shell
invenio roles add user@example.org admin
```

This only works if the `admin` role has been allowed the `administration-access`
action. The `setup-services.sh` and `setup-services-production.sh` scripts make
that grant. On an instance set up before that change, run this once:

```shell
invenio access allow administration-access role admin
```

To remove a local grant:

```shell
invenio roles remove user@example.org admin
```

To confirm which roles an account has:

```shell
invenio kcworks-users user-groups --email user@example.org
```

## Roles and access actions

| Name | Kind | What it does |
| ---- | ---- | ------------ |
| `administration` | accounts role | Managed by Profiles superadmin sync. The main nav shows administrative items to users with this role. |
| `administration-access` | access action | Checked by the administration panel and other admin permission gates. Setup grants it to `administration` and to `admin`. |
| `administration-moderation` | accounts role | Profiles-managed moderation counterpart to `administration`. Setup grants `superuser-access` to it. |
| `admin` | accounts role | Local admin role. Setup grants it `superuser-access` and `administration-access`. Not managed by Profiles sync. |
| `superuser-access` | access action | Allowed for every permission check. Setup grants it to `admin`, `administration`, and `administration-moderation`. |
| `admin-moderator` | accounts role | Receives first-upload / first-publish moderation email. Distinct from `administration-moderation`. See [Content Moderation](moderation.md). |

`invenio access allow <action> user <email>` grants an action to one account
directly. Avoid it for admin access. The main nav checks role names, not
actions, so a user-only action grant can satisfy the panel check and still hide
the administrative menu items.
