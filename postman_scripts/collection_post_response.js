// Collection > Scripts > Post-response
// Save evidence only. Do not put a universal HTTP 200 assertion here.
const resolvedUrl = pm.variables.replaceIn(pm.request.url.toString()).split("?")[0];
const fuPath = pm.variables.get("fuPath") || "/com/api/v3/final-update";

if (pm.request.method === "POST" && resolvedUrl.endsWith(fuPath)
        && pm.response.code === 200 && pm.response.headers.get("X-Stub-Mode-Effective")) {
    try {
        const sent = JSON.parse(pm.variables.replaceIn(pm.request.body.raw));
        if (sent && typeof sent === "object" && !Array.isArray(sent)) {
            pm.collectionVariables.set("last_recorded_payload", JSON.stringify(sent));
        }
    } catch (error) {
        console.log("No request snapshot saved: body was not a JSON object.");
    }
}
