/**
 * OpsPilot — Google Apps Script trigger-based automation (Stage 1 companion).
 *
 * Setup:
 *   1. Create tabs named Tasks, Employees, Alerts in your Google Sheet.
 *   2. Paste this script into Extensions > Apps Script.
 *   3. Set the script property MANAGER_EMAIL (optional, for digest emails).
 *   4. Install a time-driven trigger for `dailyOpsCheck` (e.g. every weekday 08:00)
 *      and/or an installable on-edit trigger for `onTaskEdit`.
 *
 * This file contains NO credentials or hardcoded spreadsheet IDs.
 */

var TASKS_TAB = 'Tasks';
var ALERTS_TAB = 'Alerts';
var WARNING_DAYS = 2;

function getColumnMap_(sheet) {
  var headers = sheet.getRange(1, 1, 1, sheet.getLastColumn()).getValues()[0];
  var map = {};
  headers.forEach(function (h, i) { map[String(h).trim()] = i; });
  return map;
}

function collectAlerts_() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var tasksSheet = ss.getSheetByName(TASKS_TAB);
  if (!tasksSheet) throw new Error('Missing tab: ' + TASKS_TAB);
  var col = getColumnMap_(tasksSheet);
  var required = ['task_id', 'assignee', 'department', 'priority', 'status', 'due_date'];
  required.forEach(function (name) {
    if (!(name in col)) throw new Error('Missing column in Tasks: ' + name);
  });

  var data = tasksSheet.getRange(2, 1, Math.max(1, tasksSheet.getLastRow() - 1), tasksSheet.getLastColumn()).getValues();
  var now = new Date();
  var today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
  var alerts = [['task_id', 'assignee', 'department', 'priority', 'alert_type', 'days_to_due', 'generated_at']];

  data.forEach(function (row) {
    if (String(row[col.status]).trim() === 'Done') return;
    var dueRaw = row[col.due_date];
    if (!dueRaw) return;
    var due = dueRaw instanceof Date ? dueRaw : new Date(dueRaw);
    if (isNaN(due.getTime())) return;
    var daysToDue = Math.round((due - today) / 86400000);
    var type = daysToDue < 0 ? 'Deadline Breach' : (daysToDue <= WARNING_DAYS ? 'Approaching Deadline' : '');
    if (type) {
      alerts.push([
        row[col.task_id], row[col.assignee], row[col.department],
        row[col.priority], type, daysToDue, now.toISOString()
      ]);
    }
  });
  return alerts;
}

function writeAlerts_(alerts) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sheet = ss.getSheetByName(ALERTS_TAB) || ss.insertSheet(ALERTS_TAB);
  sheet.clearContents();
  sheet.getRange(1, 1, alerts.length, alerts[0].length).setValues(alerts);
  sheet.getRange(1, 1, 1, alerts[0].length).setFontWeight('bold');
  return alerts.length - 1;
}

/** Time-driven daily check: refresh Alerts tab and email a short digest if configured. */
function dailyOpsCheck() {
  var alerts = collectAlerts_();
  var count = writeAlerts_(alerts);
  var email = PropertiesService.getScriptProperties().getProperty('MANAGER_EMAIL');
  if (email && count > 0) {
    var body = 'OpsPilot daily check: ' + count + ' task(s) overdue or due within ' +
               WARNING_DAYS + ' day(s).\n\nOpen the Alerts tab for details.';
    MailApp.sendEmail(email, 'OpsPilot Daily Operations Alert (' + count + ')', body);
  }
  return count;
}

/** Installable on-edit trigger bound to the Tasks sheet. */
function onTaskEdit(e) {
  var sheet = e && e.source ? e.source.getActiveSheet() : null;
  if (sheet && sheet.getName() === TASKS_TAB) {
    dailyOpsCheck();
  }
}
