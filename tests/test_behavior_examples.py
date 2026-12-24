"""Anonymous contract probes. Run: python3 -B tests/test_behavior_examples.py -v
These small reference fixtures do not import or certify any product.
"""
import json
import re
import sqlite3
import unittest


# A small declared grammar, not a recognizer for unrestricted natural language.
def select(source, initial, catalog):
    selected, unknown, mode = set(initial), [], None
    for sep in re.finditer(r"[^;]+", source):
        for term in re.finditer(r"(?:^|\band\b)(.*?)(?=\band\b|$)", sep.group(), re.I):
            words = term.group(1)
            m = re.fullmatch(r"\s*(?:(add|omit)\s+)?(.+?)\s*", words, re.I | re.S)
            if not m:
                continue
            op, label = m.groups()
            if op:
                mode = op.lower()
            raw = label
            key = " ".join(raw.lower().split())
            if key not in catalog or mode is None:
                i = sep.start() + term.start(1) + m.start(2)
                unknown.append((i, i + len(raw)))
            elif mode == "add":
                selected.add(key)
            else:
                selected.discard(key)
    return selected, unknown


# Independent frozen input bytes of the old fixture format, not serialized from v2.
ARCHIVED = b"sample/1\nshape=ring\n"
NEW = b'{"shape":"ring","version":2}'
def catalog_db():
    db = sqlite3.connect(":memory:")
    with db:
        db.execute("create table asset(version integer, body blob)")
        db.execute("create table history(src blob, dst blob)")
        db.execute("insert into asset values(1,?)", (ARCHIVED,))
    return db


def migrate(db, archived_bytes, fail=False):
    with db:
        ver, old = db.execute("select * from asset").fetchone()
        if (ver, old) != (1, archived_bytes) or not old.startswith(b"sample/1\nshape="):
            raise ValueError("unverified source")
        name = old.decode("ascii").splitlines()[1].split("=", 1)[1]
        data = json.dumps(dict(shape=name, version=2), sort_keys=True,
                          separators=(",", ":")).encode("ascii")
        db.execute("update asset set version=2,body=?", (data,))
        if fail:
            raise OSError("injected failure before audit")
        db.execute("insert into history values(?,?)", (old, data))


def project_frame(canonical_bytes, tick):
    return {"shape": json.loads(canonical_bytes)["shape"], "offset": tick % 3}


class Generation:
    def __init__(self):
        self.epoch, self.frame = 0, None

    def reset(self):
        self.epoch += 1
        self.frame = None
        return self.epoch

    def painted(self, epoch, pixels):
        if epoch == self.epoch and pixels.count("X"):
            self.frame = epoch


def ledger():
    db = sqlite3.connect(":memory:")
    with db:
        db.execute("create table orders(intent text primary key, item text)")
        db.execute("create table stock(q integer)")
        db.execute("insert into stock values(2)")
    return db


def submit(db, ui, epoch, key, item, prepare=lambda: None):
    saved = db.execute("select item from orders where intent=?", (key,)).fetchone()
    if saved:
        if saved != (item,):
            raise ValueError("same intent, different request")
        return saved[0]
    prepare()  # deterministic injection at completion of an async prerequisite
    with db:  # no yield between validation and the atomic local commit
        if ui.epoch != epoch or ui.frame != epoch:
            return None
        if not db.execute("update stock set q=q-1 where q>0").rowcount:
            return None
        db.execute("insert into orders values(?,?)", (key, item))
    return item


# Orthographic scanline; paint far to near and count the *surviving* object pixels.
def raster(layers, width=9):
    row = ["."] * width
    for _, left, right, glyph in sorted(layers):
        for i in range(max(0, left), min(width, right)):
            row[i] = glyph
    return "".join(row)


# Two connected 3D boxes. Child may turn a quarter turn about its local pivot.
def rig_good(base, poses, parents=None):
    parents = {"torso": "root", "arm": "torso"} if parents is None else parents
    if not {"torso","arm"} <= parents.keys() or parents["arm"] != "torso":
        return False
    for node in parents:
        seen = set()
        while node != "root":
            if node in seen or node not in parents:
                return False
            seen.add(node)
            node = parents[node]
    bx, by, bz = base
    a = (bx, by, bz, bx+2, by+1, bz+1)
    for ox, oy, oz, quarter in poses:
        x, y, z = bx+ox, by+oy, bz+oz
        if quarter not in (0,1):
            return False
        # Axis-aligned bounding boxes are exact for these two quarter-turn poses.
        b = (x,y,z,x+1,y+2,z+1) if quarter else (x,y,z,x+2,y+1,z+1)
        overlap = 1
        for i in range(3):
            overlap *= max(0, min(a[i+3], b[i+3]) - max(a[i], b[i]))
        if (x,y,z) != (a[3],a[1],a[2]) or overlap > 0:
            return False
    return bool(poses)


class Scope(unittest.TestCase):
    colors = {"lime", "ochre", "deep blue", "pearl"}

    def test_negative_inherits_and_reversal(self):
        out, pending = select("omit lime and ochre and add pearl", {"lime", "ochre"}, self.colors)
        self.assertEqual((out, pending), ({"pearl"}, []))

    def test_soft_space_and_prior_selection(self):
        for label in ("deep blue", "deep  blue", "deep\tblue"):
            out, _ = select("add "+label, {"ochre"}, self.colors)
            self.assertEqual(out, {"deep blue", "ochre"})

    def test_partial_unknown_with_original_span(self):
        src = "add pearl and New  Fiber; omit lime"
        out, pending = select(src, {"lime"}, self.colors)
        self.assertEqual(out, {"pearl"})
        self.assertEqual([src[a:b] for a,b in pending], ["New  Fiber"])

    def test_without_operator_is_not_an_add(self):
        self.assertEqual(select("lime", {"ochre"}, self.colors), ({"ochre"}, [(0,4)]))


class Artifact(unittest.TestCase):
    def test_real_fixture_lineage_and_animation_isolation(self):
        db = catalog_db()
        migrate(db, ARCHIVED)
        self.assertEqual(db.execute("select * from history").fetchone(), (ARCHIVED, NEW))
        b = db.execute("select body from asset").fetchone()[0]
        self.assertNotEqual(project_frame(b, 0), project_frame(b, 1))
        self.assertEqual(db.execute("select body from asset").fetchone()[0], NEW)

    def test_version_label_does_not_prove_old_content(self):
        db = catalog_db()
        with db:
            db.execute("update asset set body=?", (NEW,))
        with self.assertRaises(ValueError):
            migrate(db, ARCHIVED)
        self.assertEqual(db.execute("select * from asset").fetchone(), (1, NEW))

    def test_write_failure_does_not_split_audit_and_asset(self):
        db = catalog_db()
        with self.assertRaises(OSError):
            migrate(db, ARCHIVED, fail=True)
        self.assertEqual(db.execute("select * from asset").fetchone(), (1, ARCHIVED))
        self.assertEqual(db.execute("select count(*) from history").fetchone(), (0,))


class Transaction(unittest.TestCase):
    def test_unpainted_and_old_callback(self):
        db, ui = ledger(), Generation()
        old, now = ui.reset(), ui.reset()
        ui.painted(old, "..X..")
        ui.painted(now, ".....")
        self.assertIsNone(submit(db, ui, now, "one", "ring"))
        self.assertEqual(db.execute("select q from stock").fetchone(), (2,))

    def test_invalidation_during_preparation(self):
        db, ui = ledger(), Generation()
        epoch = ui.reset()
        ui.painted(epoch, raster([(0,1,3,"X")]))
        self.assertIsNone(submit(db, ui, epoch, "one", "ring", ui.reset))
        self.assertEqual(db.execute("select count(*) from orders").fetchone(), (0,))
        self.assertEqual(db.execute("select q from stock").fetchone(), (2,))

    def test_lost_reply_retry_after_state_change(self):
        db, ui = ledger(), Generation()
        epoch = ui.reset()
        ui.painted(epoch, raster([(0,1,3,"X")]))
        self.assertEqual(submit(db, ui, epoch, "one", "ring"), "ring")
        ui.reset()
        self.assertEqual(submit(db, ui, epoch, "one", "ring"), "ring")
        with self.assertRaises(ValueError):
            submit(db, ui, epoch, "one", "other")
        self.assertEqual(db.execute("select q from stock").fetchone(), (1,))
        self.assertEqual(db.execute("select count(*) from orders").fetchone(), (1,))


class Geometry(unittest.TestCase):
    def test_projection_and_occlusion(self):
        self.assertEqual(raster([(0,1,4,"X"),(1,3,7,"#")]).count("X"), 2)
        self.assertEqual(raster([(0,1,4,"X"),(1,1,5,"#")]).count("X"), 0)
        self.assertEqual(raster([(0,10,12,"X")]).count("X"), 0)

    def test_all_poses_include_gap_and_penetration(self):
        self.assertTrue(rig_good((3,1,2), [(2,0,0,0), (2,0,0,1)]))
        self.assertFalse(rig_good((3,1,2), [(2,0,0,0), (3,0,0,1)]))
        self.assertFalse(rig_good((3,1,2), [(2,0,0,0), (1,0,0,1)]))

    def test_scene_nodes_share_root(self):
        roots = {"torso":"root", "arm":"torso", "label":"unparented"}
        self.assertFalse(rig_good((0,0,0), [(2,0,0,0)], roots))
        roots["label"] = "label"
        self.assertFalse(rig_good((0,0,0), [(2,0,0,0)], roots))


if __name__ == "__main__":
    unittest.main()
