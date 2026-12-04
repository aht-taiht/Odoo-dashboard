# Dynamic Dashboard Builder for Odoo 19

No-code, drag & drop dashboards on any Odoo model — KPIs, charts, tables, top
lists, activity feeds, alerts and progress bars, each one clickable down to the
records behind the number.

| Module | What it adds |
|---|---|
| `dynamic_dashboard_builder` | The builder itself (required) |
| `dynamic_dashboard_builder_sales` | Ready-made **Sales** dashboard |
| `dynamic_dashboard_builder_crm` | Ready-made **CRM** dashboard |
| `dynamic_dashboard_builder_accounting` | Ready-made **Accounting** dashboard |
| `dynamic_dashboard_builder_hr` | Ready-made **Employees** dashboard |
| `dynamic_dashboard_builder_pos` | Ready-made **Point of Sale** dashboard |
| `dynamic_dashboard_builder_project` | Ready-made **Project** dashboard |
| `dynamic_dashboard_builder_stock` | Ready-made **Inventory** dashboard |

The app modules install themselves automatically (`auto_install`) as soon as
both the builder and the matching Odoo app are installed.

**License:** [LGPL-3](LICENSE) · **Maintainer:** [RobertHoang](https://innovasol.tech) — support@innovasol.tech

## Branch convention

| Branch | Odoo version |
|--------|--------------|
| `19.0` | Odoo 19 Community & Enterprise |

## Installation

```bash
git clone -b 19.0 git@github.com:aht-taiht/Odoo-dashboard.git
```

Add the **repo root** to your `addons_path`, then:

```bash
odoo-bin -c odoo.conf -d <db> -i dynamic_dashboard_builder --stop-after-init
```

Give the people who design dashboards the **Dashboard Editor** group
(*Settings → Users → Dynamic Dashboard*). Everyone else only views.

## Languages

The interface and the sample dashboards ship in **English** and **Vietnamese**
(`i18n/vi.po` in every module). Each user sees the language of their Odoo
preferences, numbers included (`1,234.5` / `1.234,5`).

## User guide

* English: [docs/USER_GUIDE.md](docs/USER_GUIDE.md)
* Tiếng Việt: [docs/HUONG_DAN_SU_DUNG.md](docs/HUONG_DAN_SU_DUNG.md)

## Running the tests

```bash
odoo-bin -d <db> -u dynamic_dashboard_builder --stop-after-init \
  --test-tags=/dynamic_dashboard_builder,/dynamic_dashboard_builder_sales,/dynamic_dashboard_builder_crm
```

Note the leading `/` in `--test-tags`: without it Odoo 19 runs zero tests and
reports success.
