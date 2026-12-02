// TC-S0-011-02 - Gift item data: keep each recipient, offer and amount when adding result fields
// Request > Scripts > Post-response. Prepare the request from the case workbook first.

function readBody(expectedStatus) {
    if (expectedStatus !== undefined) {
        pm.expect(pm.response.code, "HTTP status").to.equal(expectedStatus);
    }
    pm.expect(pm.response.headers.get("Content-Type") || "").to.include("application/json");
    const body = pm.response.json();
    pm.expect(body).to.be.an("object");
    pm.expect(Array.isArray(body)).to.equal(false);
    return body;
}

function readRequest() {
    return JSON.parse(pm.variables.replaceIn(pm.request.body.raw));
}

function checkNumber(actual, expected) {
    pm.expect(typeof actual, "Numeric JSON type").to.equal("number");
    pm.expect(actual).to.equal(expected);
}

function checkIdentity(body, sent) {
    const fields = ["msisdn", "service", "orderId", "ipsReferenceId", "version"];
    if (sent.offerCode !== undefined && sent.offerCode !== null) {
        fields.push("offerCode");
    }
    fields.forEach(function (field) {
        pm.expect(body[field], field).to.equal(sent[field]);
        pm.expect(typeof body[field], field + " type").to.equal("string");
    });
}

function checkFulfillment(mode) {
    const body = readBody(200);
    pm.expect(body.fulfillmentStatus).to.equal(mode);
    pm.expect(pm.response.headers.get("X-Stub-Mode-Effective")).to.equal(mode);
    pm.expect(pm.response.headers.get("X-Simulator")).to.equal("fu-v3");
    pm.expect(body.statusCode).to.equal(mode === "S" ? "0" : "5001");
    pm.expect(body.statusDesc).to.equal(mode === "S" ? "SUCCESS" : "FULFILLMENT_FAILED");
    return body;
}

function checkValidationError() {
    pm.expect(pm.response.code).to.be.at.least(200);
    pm.expect(pm.response.code).to.be.below(500);
    pm.expect([401, 403, 404, 405, 408, 429]).not.to.include(pm.response.code);
    const body = readBody();
    pm.expect(["S", "I"]).not.to.include(body.fulfillmentStatus);
    const error = body.error || body.errors || body.validationErrors;
    pm.expect(error, "Explicit validation details are required; normal F is not validation").to.exist;
    pm.expect(error === "" || error === false || error === true).to.equal(false);
    pm.expect(typeof error === "string" || typeof error === "object").to.equal(true);
    if (Array.isArray(error)) pm.expect(error.length).to.be.above(0);
    if (error && typeof error === "object" && !Array.isArray(error)) {
        pm.expect(Object.keys(error).length).to.be.above(0);
    }
    pm.expect(["unauthorized", "not_found", "simulated_timeout"]).not.to.include(error);
    pm.expect(body.fulfillmentStatus === "F" && body.statusCode === "5001").to.equal(false);
    return body;
}

pm.test("TC-S0-011-02 - Gift item data: keep each recipient, offer and amount when adding result fields", function () {
    const body = readBody(200);
    const sent = readRequest();
    pm.expect(body.fulfillmentStatus).to.equal("S");
    pm.expect(body.activationDetails.length).to.equal(sent.activationDetails.length);
    body.activationDetails.forEach(function (item, index) {
        ["serviceName", "serviceMsisdn", "offerCode", "amount"].forEach(function (field) {
            pm.expect(item[field]).to.equal(sent.activationDetails[index][field]);
        });
        pm.expect(item.status).to.equal("S");
        pm.expect(item.statusCode).to.equal("0");
        pm.expect(item.fulfillmentReferenceId).to.be.a("string").and.not.empty;
    });
});
