import networkx

import lipstick.schema


def add_unique_edge(g, u, v, **attr):
    if g.has_edge(u, v):
        raise ValueError("Duplicate edge %s -> %s" % (u, v))
    g.add_edge(u, v, **attr)


def reify(tg: lipstick.schema.TaskGraph) -> networkx.DiGraph:
    g = networkx.DiGraph()

    g.add_node("source")
    g.add_node("sink")

    for t, tv in tg.datatypes.items():
        for d in tg.devices:
            g.add_node((t, d))

            if isinstance(tg.sink, str):
                if t == tg.sink:
                    add_unique_edge(g, (t, d), "sink", **{"goal": True})
            elif isinstance(tg.sink, lipstick.schema.DataTypeDevice):
                if t == tg.sink.type_ and d == tg.sink.device:
                    add_unique_edge(g, (t, d), "sink", **{"goal": True})

            if isinstance(tg.source, str):
                if t == tg.source:
                    add_unique_edge(g, "source", (t, d))
            elif isinstance(tg.source, lipstick.schema.DataTypeDevice):
                if t == tg.source.type_ and d == tg.source.device:
                    add_unique_edge(g, "source", (t, d))

        for i in tg.interconnects:
            res = "i:%s->%s" % (i.source, i.destination)

            add_unique_edge(
                g,
                (t, i.source),
                (t, i.destination),
                **{"resource": res, "ratio": i.bandwidth / tv.size},
            )

            if i.bidirectional:
                add_unique_edge(
                    g,
                    (t, i.destination),
                    (t, i.source),
                    **{"resource": res, "ratio": i.bandwidth / tv.size},
                )

    for a in tg.algorithms.values():
        for i in a.implementations:
            add_unique_edge(
                g,
                (a.in_type, i.device),
                (a.out_type, i.device),
                **{"resource": "d:%s" % i.device, "ratio": i.throughput},
            )

    return g
