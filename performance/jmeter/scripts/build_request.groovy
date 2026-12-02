import groovy.json.JsonOutput
import groovy.json.JsonSlurper
import java.util.concurrent.atomic.AtomicLong

// PERF-S0-001 to PERF-S0-006: build independent orders for concurrent users.
def templates = vars.getObject('perf_templates')
if (templates == null) {
    def root = props.getProperty('perf.root', '.')
    templates = [:]
    ['ba', 'ab', 'zero', 'gift'].each { name ->
        templates[name] = new File(root, "data/${name}-request.json").getText('UTF-8')
    }
    vars.putObject('perf_templates', templates)
}

// One shared counter in this JMeter JVM; keep numeric IDs unique across threads.
def counter
synchronized (props) {
    counter = props.get('com.perf.orderCounter')
    if (counter == null) {
        counter = new AtomicLong(System.currentTimeMillis() * 100000L)
        props.put('com.perf.orderCounter', counter)
    }
}

// PERF-S0-006: deterministic rotation, approximately equal shares over a run.
def routes = ['BA_S', 'BA_F', 'AB_S', 'AB_F', 'ZERO_S', 'GIFT_I']
def route = 'BA_S'
if (props.getProperty('workload', vars.get('perf_workload')) == 'mixed') {
    route = routes[(ctx.getThreadNum() + vars.getIteration() - 1) % routes.size()]
}
def templateName = [BA_S: 'ba', BA_F: 'ba', AB_S: 'ab', AB_F: 'ab',
                    ZERO_S: 'zero', GIFT_I: 'gift'][route]
def mode = [BA_S: 'S', BA_F: 'F', AB_S: 'AB_S', AB_F: 'AB_F',
            ZERO_S: 'ZERO_S', GIFT_I: 'I'][route]
def payload = new JsonSlurper().parseText(templates[templateName])
payload.orderId = counter.incrementAndGet().toString()
payload.ipsReferenceId = counter.incrementAndGet().toString()

vars.put('request_body', JsonOutput.toJson(payload))
vars.put('stub_mode', mode)
vars.put('route', route)
vars.putObject('perf_request', payload)

// Fixed labels avoid one dashboard row per order ID.
sampler.setName(ctx.getThreadGroup().getName() + ' | ' + route)
