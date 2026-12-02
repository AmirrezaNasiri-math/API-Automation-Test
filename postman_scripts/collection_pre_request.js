// Collection > Scripts > Pre-request
// These variables do not insert or repair any field in your JSON body.
if (pm.request.method === "POST") {
    pm.variables.set("order_id", "QA-" + pm.variables.replaceIn("{{$guid}}"));
    pm.variables.set("reference_id", Date.now().toString() + Math.floor(Math.random() * 100000).toString().padStart(5, "0"));
}
