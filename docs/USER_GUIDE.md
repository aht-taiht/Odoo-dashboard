# User Guide — Dynamic Dashboard Builder (Odoo 18)

A drag-and-drop dashboard builder for Odoo 18. Put together KPIs, charts, tables,
top lists and alerts from any model you are allowed to read, without writing code.
Click any number and Odoo opens exactly the records that make it up.

*Tiếng Việt: [HUONG_DAN_SU_DUNG.md](HUONG_DAN_SU_DUNG.md)*

![Sales dashboard](images/en/sales_dashboard.png)

---

## 1. Installation

| Module | Installed when |
|---|---|
| `dynamic_dashboard_builder` | Always: this is the builder |
| `dynamic_dashboard_builder_sales` | Automatically, with the **Sales** app |
| `dynamic_dashboard_builder_crm` | Automatically, with the **CRM** app |
| `dynamic_dashboard_builder_accounting` | Automatically, with **Invoicing / Accounting** |
| `dynamic_dashboard_builder_hr` | Automatically, with the **Employees** app |
| `dynamic_dashboard_builder_pos` | Automatically, with **Point of Sale** |
| `dynamic_dashboard_builder_project` | Automatically, with the **Project** app |
| `dynamic_dashboard_builder_stock` | Automatically, with the **Inventory** app |

Install `dynamic_dashboard_builder` only. The sample modules follow the apps you
already use, and each of those apps gets a **Dashboard** entry at the start of its
menu.

## 2. Languages

The builder and the sample dashboards ship in **English** and **Vietnamese**. Each
person sees the language set in their own preferences (*avatar → My Preferences →
Language*). Numbers use that language's separators: `1,234.5` in English,
`1.234,5` in Vietnamese, on KPIs, chart axes and tooltips alike.

To get Vietnamese, add it once in *Settings → Languages → Add Languages*. Odoo then
loads the translations of every installed module, this one included. Another
language needs only a standard `.po` file in each module's `i18n/` folder.

## 3. Access rights

| Who | Can |
|---|---|
| Every employee (`Internal User`) | View dashboards, click through to records, print, share a link |
| **Dashboard Editor** group | Add, change, delete and arrange widgets and queries |

Grant the group in *Settings → Users & Companies → Users → (the person) → Access
Rights tab → Productivity → Dynamic Dashboard → Dashboard Editor*, then save.
Administrators get it on install. People outside the group **do not see** the
*Edit mode* button.

![Granting Dashboard Editor on the user form](images/en/guide_rights.png)

**A dashboard is shown only to the groups chosen in "Visible To".** The Sales
Dashboard, for example, is shown only to people with Sales rights. Whether someone
may read the DATA is still Odoo's call: a widget that reads invoices shows *"You are
not allowed to read the data of model …"* inside its own frame for someone without
Accounting rights. A dashboard never widens anyone's access.

## 4. Viewing a dashboard

Open *Sales → Dashboard* (likewise CRM, Accounting, Employees, Point of Sale,
Project and Inventory).

![Reading a dashboard: the parts you can click](images/en/guide_view.png)

| Widget | Shows | Clicking it |
|---|---|---|
| **KPI** | One aggregated number (sum, count, average…) | Opens the list of records behind the number |
| **Progress** | The number against a target, as a % bar | Same as KPI |
| **Alert** | "N matching records" | Opens exactly those N records |
| **Chart** (bar, line, area, pie) | A measure per group | Click a bar or slice → the list of that group only |
| **Data Table** | One row per group | Click a row → the list of that group |
| **Top List** | The N records with the largest measure | Click a row → the record's form |
| **Activity** | The N newest records | Click a row → the record's form |
| **Text** | A note you typed | — |

![Clicking the December bar opens exactly December's 15 orders](images/en/guide_drilldown.png)

In the picture, the *Total* column of the list adds up to 89,889, exactly the
height of the December bar. The period of the group comes from the server and is
never re-computed in the browser, so the list always matches the number you clicked.

**Cumulative charts:** the March point is the total from the start of the period to
the end of March. Clicking it opens every record from the start of the period to
March, not March alone, so the number on the chart matches the total of the list.

**Toolbar** (top right):

- 🖨 **Print dashboard** — the printout holds only the dashboard, charts included.
- 📄 **Export PDF** — opens the print dialog; choose *Save as PDF* as the destination.
- 🔗 **Share link** — copies the address. The recipient still has to log in and
  have the rights.

**On a phone:** KPI, Progress and Alert widgets sit two per row, charts and tables
take the full width. Edit mode is available only on screens 768 px wide or more:
the drag handles are too small to hit reliably with a finger.

![The Sales dashboard on a phone](images/en/guide_mobile.png)

## 5. Building a dashboard (Dashboard Editor group)

![Edit mode: widget palette, drag handle, delete button, resize edges, property panel](images/en/guide_edit.png)

1. Click **Edit mode**. The widget palette appears on the left, the property panel
   on the right.
2. **Add a widget:** click a type in the *Add Widget* palette. The new widget
   appears at the end of the dashboard, named *New KPI*, *New Bar Chart*…
3. **Select a widget to change it:** click its title; a red outline marks it.
4. **Reorder:** drag the ☰ handle at the start of the widget to its new place.
5. **Resize:** drag the right edge to change the width (on a 12-column grid), drag
   the bottom-right corner (the orange triangle) to change the height.
6. **Delete:** click 🗑 on the widget and confirm. This cannot be undone. The
   widget's query is kept so another widget can use it.
7. Click **View mode** to go back to viewing.

Every change is **saved as you make it**; there is no Save button.

### The property panel

![Property panel of the Revenue by month chart](images/en/guide_panel.png)

| Setting | Meaning |
|---|---|
| Widget title | The text at the top of the widget |
| Auto refresh | Off / 5 seconds / 30 seconds / 1 minute / 5 minutes / 15 minutes. The widget reloads its own figures |
| Plot style: Cumulative (running total) | Bar, line and area charts only |
| Color, Icon | 5 colors and 16 built-in icons |
| Target (for %) | Progress widgets only: the number the % is computed against |
| Content | Text widgets only |
| **Query** | Where the widget's figures come from. Pick an existing query to **reuse** it, or *+ Create new query...* |
| **Data source (Model)** | The Odoo table to read, e.g. *Sales Order* (`sale.order`), *Lead/Opportunity* (`crm.lead`). Names follow your language. Technical models (`ir.*`, users, groups) are not offered. When the widget has no query yet, picking a model makes the builder create one just for it |
| **Measure** | The numeric field to aggregate. Only numeric fields **stored in the database** are listed |
| **Group by** | Charts and Data Tables only: splits the measure by this field |
| Time unit | When grouping by a date: Day, Week, Month, Quarter, Year. Month by default |
| **Filter** | Which records count, built with Odoo's standard condition picker, relative dates such as "last 30 days" included |

> **Reusing a query:** several widgets can point to one query, e.g. the *Total
> revenue* KPI and the *Revenue by month* chart. Change the query's filter and
> **every widget using it** follows. To make a widget run on its own, choose
> *+ Create new query...*.
>
> If the query is also used on a dashboard **you cannot see**, you cannot change
> its figures (model, measure, group by, filter, aggregator) or delete it, so you
> never change the numbers on someone else's dashboard by accident.

### Example: an "Open quotations value" KPI

The total amount of the quotations not yet confirmed, i.e. in status *Quotation* or
*Quotation Sent*. The numbers in the picture are the order of the clicks.

![Building the Open quotations value KPI in eight steps](images/en/guide_kpi.png)

1. *Edit mode* → click **KPI Number** in the palette. A *New KPI* widget appears at
   the end of the dashboard.
2. Click the *New KPI* title to select it.
3. *Widget title* → type *Open quotations value* and press Enter.
4. *Color*, *Icon* → optional (gold and a document icon in the picture).
5. *Data source (Model)* → type *Sales Order* → pick it. The *Query* box now shows
   *Sales Order Query*: the builder created a query for this widget alone.
6. *Measure* → pick *Total* (`amount_total`). The widget shows the total of every
   order straight away.
7. *Filter* → *New Rule* → change the field to *Status*, operator *is in*, then pick
   *Quotation* and *Quotation Sent*.
8. On the demo data the result is **7,210**, the total of the 5 open quotations.
   Click *View mode*, then click the number to open exactly those 5 quotations.

> The default aggregator is *Sum*. For a KPI that **counts** quotations instead of
> adding up their amounts, set the query's *Aggregator* to *Count* on the query
> page (section 7).

## 6. Sample dashboards

| App | Widgets included |
|---|---|
| **Sales** | Total revenue · Confirmed orders · Average order value · Pending quotations · Revenue by month · Share by sales team · Revenue by salesperson · Revenue by customer · Largest orders · Recent orders |
| **CRM** | Open opportunities · Expected revenue · Weighted forecast · Unassigned opportunities · Pipeline by stage · Opportunities by source · Cumulative expected revenue by day (this year) · Expected revenue by salesperson · Highest-value opportunities · Newest opportunities |
| **Accounting** | Total invoiced revenue · Accounts receivable · Total purchase costs · Overdue invoices · Revenue by month · Revenue by journal · Revenue by customer · Outstanding balance by customer · Largest invoices · Recent invoices |
| **Employees** | Total employees · Departments · Job positions · Employees without a department · Employees by department · Employees by work location · Employees by job title · New employees |
| **Point of Sale** | POS revenue · Transactions · Average order value · Unfinished orders · Revenue by day · Share by point of sale · Revenue by session · Revenue by cashier · Largest orders · Recent transactions |
| **Project** | Open tasks · Active projects · Allocated hours · Overdue tasks · Tasks by stage · Tasks by priority · Tasks by project · Workload by assignee · Newest tasks |
| **Inventory** | Total quantity on hand · Reserved quantity · Transfers ready · Late transfers · Stock by location · Open transfers by operation type · Stock by product · Open transfers |

A sample dashboard is only a **starting point**: change, add and delete as you like.
**Upgrading the module does not overwrite your changes.** A sample widget you
deleted does come back on upgrade, which is how Odoo treats sample data.

## 7. Managing queries

The list of all queries is at:

```
/odoo/action-dynamic_dashboard_builder.action_dynamic_dashboard_builder_query
```

This is where you set a query's **Aggregator** (Sum, Average, Count, Minimum,
Maximum; the property panel has no box for it yet, so a new query starts as *Sum*)
and see which widgets use which query.

## 8. FAQ

**A widget says "You are not allowed to read the data of model …"**
Your account may not read that model. Ask an administrator for rights on the
matching app, or ask an editor to change the widget's data source.

**The field I need is missing from "Measure" / "Group by"**
Only fields stored in the database can be aggregated. Computed fields that are not
stored (e.g. *Amount to invoice*) are hidden on purpose.

**Changing the data source cleared Measure / Group by / Filter**
By design: they belonged to the old model and mean nothing to the new one. If the
query is **shared with another widget**, even on a dashboard you cannot see, the
builder creates a new query for the widget you are editing and the others keep
their data source. Picking the model already in use clears nothing.

**"Query … is also used on a dashboard you cannot see"**
The query also feeds a widget on a dashboard restricted to another group. Choose
*+ Create new query...* in the *Query* box to give your widget its own query, then
edit that one. Someone who can see every dashboard using the query (usually an
administrator) can still edit it.

**The sample dashboard stays in Vietnamese for an English user (or the other way round)**
The database was set up with a version before 18.0.1.2.0, when the sample texts
were stored in Vietnamese. Update the modules (`-u dynamic_dashboard_builder`) to load
the translations. Sample records you never edited keep their old text, because
Odoo does not overwrite sample data on upgrade; retype the title in the property
panel, or uninstall and reinstall the sample module if you have not customised it.

## 9. Support

support@innovasol.tech · https://innovasol.tech
