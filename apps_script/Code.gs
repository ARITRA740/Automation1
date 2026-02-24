/**
 * Google Apps Script bridge for calling Python router service.
 * Set ROUTER_ENDPOINT and ROUTER_API_KEY in Script Properties.
 */

function routeLeadWithPythonRouter(lead, aiOutput, duplicateFound) {
  var props = PropertiesService.getScriptProperties();
  var endpoint = props.getProperty("ROUTER_ENDPOINT");
  var apiKey = props.getProperty("ROUTER_API_KEY");

  if (!endpoint) {
    throw new Error("Missing ROUTER_ENDPOINT in Script Properties");
  }

  var payload = {
    lead: lead,
    ai_output: aiOutput,
    duplicate_found: !!duplicateFound
  };

  var options = {
    method: "post",
    contentType: "application/json",
    muteHttpExceptions: true,
    payload: JSON.stringify(payload),
    headers: apiKey ? { "x-api-key": apiKey } : {}
  };

  var response = UrlFetchApp.fetch(endpoint + "/route", options);
  var code = response.getResponseCode();
  var body = response.getContentText();

  if (code < 200 || code >= 300) {
    throw new Error("Router service error " + code + ": " + body);
  }

  return JSON.parse(body);
}

