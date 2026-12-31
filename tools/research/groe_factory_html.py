"""Exact static HTML selectors for public original verification, not scraping policy.

Only independently reviewed selectors may reach this module. No browser, JS,
network, CSS/XPath, inference, or partial document matching. Ambiguous or
unsupported tables hold. The caller still verifies the complete original hash
and all source-side semantic axes before it can prepare a factual packet.
"""
from dataclasses import dataclass, field
from html.parser import HTMLParser


class HTMLHold(ValueError):
    pass


def require(ok):
    if not ok:
        raise HTMLHold('Ambiguous or unsupported static HTML selector')


VOID = frozenset('area base br col embed hr img input link meta param source track wbr'.split())
UNSAFE = frozenset('script style template noscript iframe object embed svg canvas math'.split())
MAX_NODES = 150_000
MAX_DEPTH = 100


@dataclass
class Node:
    tag: str
    attrs: dict
    parent: object = None
    parts: list = field(default_factory=list)

    def children(self, tags):
        return [p for p in self.parts if isinstance(p, Node) and p.tag in tags]

    def visible(self):
        node = self
        while node is not None:
            a = node.attrs
            if (node.tag in UNSAFE or 'hidden' in a or 'inert' in a
                    or a.get('aria-hidden', '').lower() == 'true'
                    or 'style' in a):
                return False
            node = node.parent
        return True

    def text(self):
        require(self.visible())
        def collect(node):
            for item in node.parts:
                if type(item) is str:
                    yield item
                else:
                    require(item.visible() and item.tag not in ('table', 'form', 'input', 'select', 'button'))
                    if item.tag == 'br':
                        yield ' '
                    else:
                        yield from collect(item)
        return ' '.join(''.join(collect(self)).split())


class Static(HTMLParser):
    def __init__(self, raw):
        super().__init__(convert_charrefs=True)
        self.root = Node('root', {})
        self.stack = [self.root]
        self.nodes = []
        require(type(raw) is bytes and 0 < len(raw) <= 16 * 1024 * 1024)
        # No guess about other encodings; an independently verified UTF-8
        # original is the supported first lane.
        self.feed(raw.decode('utf-8-sig', errors='strict'))
        self.close()

    def handle_starttag(self, tag, attrs):
        require(len(self.nodes) < MAX_NODES and len(self.stack) < MAX_DEPTH)
        require(len({k for k, _ in attrs}) == len(attrs))
        node = Node(tag, {k: v or '' for k, v in attrs}, self.stack[-1])
        self.stack[-1].parts.append(node)
        self.nodes.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.stack.pop()

    def handle_endtag(self, tag):
        # Normal HTML optional end tags are tolerated outside tables; the
        # table structure itself is checked strictly by the selector below.
        for i in range(len(self.stack)-1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        self.stack[-1].parts.append(data)

    def element(self, key):
        require(isinstance(key, str) and key)
        nodes = [n for n in self.nodes if n.attrs.get('id') == key]
        require(len(nodes) == 1)
        return nodes[0]

    @staticmethod
    def only_children(node, tags):
        require(all((type(p) is str and not p.strip()) or
                    (isinstance(p, Node) and p.tag in tags) for p in node.parts))

    def table(self, key):
        require(isinstance(key, str) and key)
        matches = []
        ids = [n for n in self.nodes if n.attrs.get('id') == key]
        require(len(ids) <= 1 and all(n.tag == 'table' for n in ids))
        for n in self.nodes:
            if n.tag != 'table':
                continue
            captions = n.children({'caption'})
            if n.attrs.get('id') == key or (n.visible() and len(captions) == 1 and captions[0].text() == key):
                matches.append(n)
        require(len(matches) == 1)
        table = matches[0]
        require(table.visible())
        self.only_children(table, {'caption','colgroup','thead','tbody','tfoot','tr'})
        require(len(table.children({'caption'})) <= 1)
        # Nonrectangular, compound, nested or merged tables are not silently
        # flattened. Exact row and column labels must identify one cell.
        rows = table.children({'tr'})
        sections = table.children({'thead','tbody','tfoot'})
        require(not (rows and sections))
        if sections:
            require(sum(s.tag == 'thead' for s in sections) <= 1 and not any(s.tag == 'tfoot' for s in sections))
            for section in sections:
                self.only_children(section, {'tr'})
            rows = [r for s in sections for r in s.children({'tr'})]
        require(2 <= len(rows) <= 10000)
        values = []
        for i, row in enumerate(rows):
            require(row.visible())
            cells = row.children({'th','td'})
            self.only_children(row, {'th','td'})
            require(cells)
            require(all(c.attrs.get('colspan','1') == '1' and c.attrs.get('rowspan','1') == '1' for c in cells))
            require((all(c.tag == 'th' for c in cells) if i == 0 else cells[0].tag == 'th'))
            values.append([c.text() for c in cells])
        headers = values[0]
        require(len(headers) >= 2 and all(headers) and len(set(headers)) == len(headers))
        require(all(len(r) == len(headers) and r[0] for r in values[1:]))
        labels = [r[0] for r in values[1:]]
        require(len(set(labels)) == len(labels))
        return headers, values[1:]


def select(raw, selector):
    require(type(selector) is tuple and all(isinstance(p,str) and p for p in selector))
    doc = Static(raw)
    if len(selector) == 2 and selector[0] == 'element':
        node = doc.element(selector[1])
        require(node.tag in ('h1','h2','h3','h4','h5','h6','p','span','div','caption','th','td','time','dt','dd'))
        return node.text()
    if len(selector) == 4 and selector[0] == 'table':
        headers, rows = doc.table(selector[1])
        selected = [r for r in rows if r[0] == selector[2]]
        require(len(selected) == 1 and selector[3] in headers)
        return selected[0][headers.index(selector[3])]
    raise HTMLHold('Unsupported static HTML selector')
