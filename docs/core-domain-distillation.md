# Core Domain Distillation - Tiferet H5

**Status:** Draft - **Domain:** Hierarchical Data Archives
**Companion:** docs/domain-vision.md

## 1. Purpose of this document

The vision statement says what the H5 domain is for. This document says how the domain works: its vocabulary, its behaviors, the rules those behaviors keep, and how the parts relate to each other. It is written for the people who know the domain: scientists, analysts, data stewards, and the experts who design how an application keeps large, typed, long-lived data. Read it before you propose a change to how archives, places, tables, or shapes behave.

Sections of this document are numbered so that other documents can cite a specific claim by its number. This document never cites those other documents back.

Some parts of the domain may be settled in analysis before they are in place. Parts marked **intended** describe how the domain should work, as agreed, and are not yet fully in place. Every behavior here describes the domain as it works today unless it is marked **intended**. The agreements marked intended are: a deliberate, opt-in rewrite of a stored table's shape (5.7); per-column declared optionality with a presence indicator (5.8); mutation and removal across every kind of place and fact, with in-place editing of records (5.2, 5.4, 5.5, and 5.6); and the multi-read, single-write access model, with reads that never take a writer's place, an archive-level writer guard, and a conflict reported as a conflict (5.11). A comparison of this document with the domain as it works today also found rules that are stated here as the way the domain works but are not yet fully kept. Each of those is now stated as it stands today and marked intended where it is not yet kept: every opening mode carried out and every close releasing the archive (5.1), checking the kind of place on lookup (5.2), every stream resolving when it is asked for (5.4), attributes held to their three kinds of value and cleared facts removed (5.6), the default of a left-out value standing (5.8), compaction that never discards the archive (5.10), and honest, consistent failures everywhere (5.11). The directions that remain unsettled are collected in 8.3 and Section 10 as open questions, not as agreements.

## 2. The core domain, restated precisely

The core domain of H5 is **the keeping of typed, hierarchical data at addresses, so that it can be written once, read in many ways, checked against its declared shape, and kept compact**.

It has one shape:

> **Place** - **Shape** - **Record** - **Read** - **Keep**

Data is placed at an address in a tree of named places. A table at that address is given a declared shape. Records and facts are written to it, and a typed record may instead be kept as a group of its own. They are read back by address, range, or condition, one at a time or all at once. The archive is then kept compact and honest through indexes, compression, compaction, and shape checks. Throughout, the place, identified by its path, is the unit that carries facts, tables, arrays, shape stamps, and indexes.

The domain has four axes of variation:

1. **Layout of the places** - which groups an application creates, how deep they go, and what each one holds. The domain provides the kinds of place. The application provides the layout.
2. **Shape of the records** - whether a typed record is kept as a row of a table or as a group of its own, and, for a table, the columns, their names, and their kinds. The domain provides the two homes and the kinds of column. The application provides the choice of home and the columns.
3. **Lens of reading** - everything, a range of records, the records that meet a condition, or a steady stream of either, with or without an index behind the condition.
4. **Economy of storage** - whether data is compressed, whether indexes are kept, and when the archive is compacted.

Everything else, such as addressing, writing records, recording facts, honoring absence, checking shapes, and reporting failures, is the same job whatever the layout, shape, lens, or economy.

## 3. Ubiquitous language

**Archive** - this domain's unit of storage: one hierarchical file that holds a tree of places, with everything that describes and organizes them. An archive is created, opened, read, written, and closed as a whole.

**Open mode** - how an archive is opened: for reading only, for reading and changing an existing archive, for writing a fresh archive that discards what was there, for writing a fresh archive only if none exists, or for adding to an archive and creating it if it is absent. Adding is the careful default, because it never discards anything.

**Place** - anything addressable in the tree: a group, a table, or an array. Every place has a path. A place may have a title.

**Path** - the address of a place, written as names joined by slashes from the root, such as /features/calc/steps.

**Group** - a place that holds other places. A group is the only kind of place that can have places beneath it. A group may also be the home of one typed record, which keeps the record's fields as the group's own facts and may keep its longer, optional, or nested parts as places beneath it.

**Table** - a place that holds an ordered run of table records, each with the same columns.

**Column** - a named, typed slot in every record of a table. A column has a name and a kind, may have a default, and may have an explicit position. **Intended:** a column of any kind may also be declared optional, meaning that a record may leave its value unrecorded.

**Column kind** - the kind of value a column holds: text of a fixed width, a whole number, a decimal number, or a yes or no.

**Record** - one typed thing kept in the archive, made of named, typed fields. A record may be kept as a table record or as a group-backed record, whichever the situation calls for.

**Table record** - a record kept as one row of a table: one value for each column. Table records keep the order in which they were added.

**Group-backed record** - a record kept as a group of its own. Its fields are kept as the group's own facts, and any part that is variable in length, optional, or made of child records is kept as a place beneath the group, such as an array or a table. It is found by the path of its group.

**Array** - a place that holds one sequence, written whole when it is created: a sequence of numbers laid out in one or more dimensions, the byte contents of a file, or variable-length long text.

**Attribute** - a small named fact attached to any place, such as a version label or a name. An attribute has one value, which is text, a number, or a yes or no.

**Place facts** - all the attributes of one place, read or written together as a single description of that place.

**Record collection** - the table records of one table, read or written together as a single description of a set of things.

**Declared shape** - the columns and kinds an application says a table should have. It is written once and is the standard against which a stored table is judged.

**Stored name** - the short name a column or an attribute has inside the archive. The application may work with a longer, friendlier name for the same fact. Either name can be used to read the fact back.

**Shape drift** - any disagreement between a declared shape and a stored table: a declared column that is missing, a stored column that is not declared, a column of a different kind, or a text column of a different width.

**Shape check** - the comparison that finds shape drift. It reports every disagreement and changes nothing. **Enforcing** a shape check means turning a reported disagreement into a failure.

**Shape stamp** - a short, derived fingerprint of a declared shape, kept as an attribute on the table's own place. Two identical declared shapes always give the same stamp. Any change to a column's name, kind, or text width changes it.

**Condition** - a statement about the values in a column, such as a price above ten, used to choose which table records are read or removed.

**Range** - a stretch of a table's records by position, from a start to a stop.

**Stream** - reading table records one at a time, in order, without holding the whole result at once.

**Index** - a fully sorted lookup kept for one column so that conditions on that column are answered without scanning the whole table.

**Compression** - an optional reduction of stored size, chosen when a table or an array is created. It trades processing time for space.

**Compaction** - rewriting the archive with only live data, so that space left by removed records is returned.

**Absence stand-in** - the value stored in place of a left-out value. Today, for an optional text it is the empty text. For a number it is zero. For a yes or no it is no.

**Presence indicator** - **intended:** a companion mark kept beside the value of a column declared optional, recording whether the value was given at all, so that an unrecorded value is never confused with empty text, zero, or no.

**Shape-overwrite permission** - **intended:** an explicit permission, given for one operation, to rewrite a stored table onto a different declared shape. Without it, a difference between the presented shape and the stored shape never changes the stored table.

**Lossy shape change** - **intended:** a change of shape that can lose stored information, such as narrowing a text column, dropping a stored column that is no longer declared, or changing a column's kind. An additive shape change, such as adding a declared column or widening a text column, loses nothing.

**Multi-read, single-write** - the archive access model: multiple readers may inspect an archive at the same time, while at most one writer may modify it at a time, and a writer does not share the archive with readers.

**Writer guard** - **intended:** an archive-level check that refuses a writer that would overlap another writer, or a reader, instead of leaving that refusal to the application.

**Archive failure** - any failure of the archive as storage, always reported as such with the original cause kept beside it.

## 4. What the domain reads and operates on

**The data.** Records, facts, sequences of numbers, the byte contents of files, and long text that an application wants to keep: items in a catalog, steps in a feature, readings from an instrument, a stored file, a long description. The domain reads them as typed values at addresses and never needs to know what they mean.

**The layout.** The application's own choice of groups and paths is read as the vocabulary against which everything is placed and found. Whatever a path names must exist before it is asked for, or be created along with the thing placed there.

**The declared shapes.** Each table's columns and kinds are stated once by the application and are read as the standard for that table.

**The questions.** A read is a path, and optionally a range or a condition. A removal is a path and a condition. A shape check is a path and a declared shape.

**The conventions that give the domain its leverage.** A concept that needs both facts about itself and a collection of child records keeps its facts on a group and its records in a table beneath that group. Where the concept is itself one typed record that is better served as a group, that same arrangement is the record: the group is the record, its facts are the record's fields, and the places beneath it hold the record's longer, optional, or nested parts. Paths run from the root and nest in a way that reads like an outline of the application's concepts. A shape stamp sits on the table it describes, never on the group that holds it, because one group can hold several tables, each with its own shape. Short stored names stand in for longer working names. An application states each shape once and reuses it.

## 5. The behaviors

### 5.1 Archives: opening, closing, and existing

*Making an archive available and releasing it safely.*

An archive is opened in one of five modes. Reading only and reading with changes both require the archive to exist and to carry a recognized archive name ending. Writing fresh discards whatever was there. Writing fresh only if none exists refuses to proceed when the archive is already there. Today that mode is named as one of the five, but it is not carried out, and asking for it fails without being reported as an archive failure. **Intended:** writing fresh only if none exists is carried out as described, and any mode that cannot be carried out is refused as an archive failure. Adding creates the archive if it is absent and never discards anything. For every mode that writes, the folder that will hold the archive must already exist. An unrecognized mode is refused. Opening an archive that is already open is refused, and any operation attempted before an archive is open is refused.

Closing an archive saves anything still waiting to be written and then releases it. Today a failure while saving pending writes can leave the archive held open. **Intended:** closing always releases the archive, whether or not saving pending writes went wrong. An application may also ask to save pending writes without closing, which is the way to be sure of durability after a large batch.

Whether an archive exists can be asked without opening it, and asking never creates it.

**Agnostic or variable:** agnostic. The same for every layout, shape, lens, and economy.

### 5.2 Places: groups, paths, and titles

*Giving data an address and a home.*

A group is created at a path, with an optional title. By default, any enclosing groups that do not yet exist are created along with it. A group can be asked for by path, and asking for one that does not exist is a failure. Whether a place exists at a path can be asked at any time. Today, asking for a group, a table, or an array returns whatever place is found at the path, even when it is a place of another kind. **Intended:** asking for a group, a table, or an array checks the kind of the place found there, and refuses, as an archive failure, when the place is of a different kind. Creating a table or an array at a path likewise creates any enclosing groups that are missing, so placing data never needs a separate step to build its surroundings.

Today a group, once placed, cannot be removed through the domain. **Intended:** a group may be removed, together with everything beneath it, as a deliberate change.

**Agnostic or variable:** variable along the layout axis. The behaviors are the same for every application. The groups and paths differ for each archive.

### 5.3 Tables: declaring and creating

*Giving typed records a home.*

A typed record has two possible homes, and the application chooses the one the situation calls for. It may be kept as a row in a table, which suits a uniform collection of fixed-width records that are read by range or by condition. Or it may be kept as a group of its own, which suits a record that carries its own facts as attributes alongside parts that are variable in length, optional, or nested, such as an array of long text or a table of child records (5.4 and 5.5). The rest of this section describes the table as a home. The group as a home is described in 5.2 and 5.6, and the two are set side by side in 5.4.

A table is created at a path from a declared shape, with an optional title and an optional choice of compression. The columns, their names, their kinds, and the widths of text columns are fixed when the table is created and cannot be changed in place afterward. Asking for a table that does not exist is a failure. Asking for a table "or creating it" returns the stored table unchanged when it exists, and creates it from the declared shape when it does not. The compression choice applies only when a table is created. A stored table keeps whatever compression it was created with. Today a table can have its records removed, but the table itself cannot be removed or moved through the domain. **Intended:** a table may be removed as a whole, as a deliberate change.

**Agnostic or variable:** variable along the shape axis. The kinds of column are fixed by the domain. The columns are the application's.

### 5.4 Records: adding, reading, and removing

*Writing records and getting them back in the form people expect.*

A typed record is written, read, changed, and removed according to the home it was given (5.3). The paragraphs that follow describe table records first, and then group-backed records.

Table records are added to the end of a table, one or many at a time, and are saved when the batch is complete. A text value is stored in the table's own form and is handed back as ordinary text. A column named in a record that the table does not have is a failure.

Table records are read in four ways: all of them, a range by position, only those that meet a condition, or as a stream in order. A read by range and a read by condition are alternatives. When a condition is given it decides which records are returned. Reading returns ordinary values, never storage artifacts, so text comes back as text and numbers as numbers. A stream resolves its path and condition when it is asked for, so a missing place or a malformed condition is a failure at that moment, and only the handing back of the records themselves is spread out over time. Today a stream of a record collection waits until its first record is asked for before it resolves its path. **Intended:** every stream, including a stream of a record collection, resolves its path and condition when it is asked for.

Table records are removed by condition, and the count removed is reported. Removal does not make the archive smaller. Table records have no individual identity in the domain: the way to change a table record today is to remove it and add its replacement, which puts the replacement at the end.

**Intended:** table records that meet a condition may be edited in place, so that matching records are updated where they stand, without being removed and appended again, and the order of records is preserved. Editing in place stands alongside the current adding and removing, and does not replace them.

A group-backed record is written by creating its group, when the group is not already there, and setting the record's fields as the group's own facts (5.2 and 5.6). The parts that do not belong in a fact, such as long text, the byte contents of a file, or a set of child records, are written as places beneath the group: an array or a table. It is read back by the path of its group, as place facts, and handed back as a typed record with ordinary values, while its child places are read by their own paths beneath it. It is changed by setting its facts again with new values, and, as intended, by replacing the contents of an array beneath it. Today a group-backed record cannot be removed as a whole, because its group, its attributes, and its child places cannot be removed through the domain, and a fact that is cleared can leave its old value behind (5.6). **Intended:** a group-backed record may be removed as a whole, together with its facts and everything beneath it, a cleared fact is removed with it, and an array beneath it may have its contents replaced (5.2, 5.5, and 5.6).

**Agnostic or variable:** variable along the lens axis and the layout axis. A read by range, by condition, and as a stream differ, and so do the two homes of a record. The typing of values is the same for both homes.

### 5.5 Arrays: numbers, file bytes, and long text

*Keeping a sequence beside the records that describe it.*

An array is created at a path from one sequence, with an optional title. The sequence may be a sequence of numbers laid out in one or more dimensions, the byte contents of a file, or variable-length long text. Long text kept in an array is stored at its own length, so it does not force needless padding into a fixed-width text column across every row of a table, including the rows of records that never use that field, even though space for the column would otherwise be allocated for every row. This is one reason a typed record with long text, or with parts that many records leave unused, may be kept as a group-backed record with an array beneath it (5.3 and 5.4). Without compression it is stored plain. When compression is asked for, it is stored in a chunked form that can be compressed, so the choice to compress changes how the sequence is stored, not what it holds. An array can be asked for by path, and asking for one that does not exist is a failure. The domain creates and fetches arrays and does not today define changing or removing one after it has been created. **Intended:** an array may have its contents replaced, and an array may be removed, as a deliberate change.

**Agnostic or variable:** agnostic. Only the economy axis varies, through the compression choice.

### 5.6 Facts: attributes on places

*Describing a place with small named facts.*

An attribute is set on a place by name. One attribute can be read by name, or all of a place's own facts can be read together as place facts. The facts the archive keeps for itself, such as storage details and the place's title, are not part of a place's own facts and are never returned with them. Setting or reading a fact on a place that does not exist is a failure. Text comes back as text and numbers as ordinary numbers. Today an attribute can be given a value of any kind, beyond text, a number, or a yes or no. **Intended:** an attribute is held to text, a number, or a yes or no, and a value of any other kind is refused as an archive failure. Asking for an attribute by name that the place does not have is a failure; today that failure is not always reported as an archive failure (5.11).

An attribute can be set again with a new value, but today it cannot be removed. **Intended:** an attribute may be removed from a place, as a table may be removed. Today, when place facts are written together and a field that is not declared optional is cleared, its stored attribute is left as it was, so the old value comes back on the next read. **Intended:** when a field of place facts is cleared, its stored attribute is removed, so that a cleared fact reads back as cleared and never as the value it had before.

**Agnostic or variable:** agnostic. What the facts say is the application's. How they are kept and read is the same everywhere.

### 5.7 Shapes: declaring, checking, stamping, and changing

*Keeping a stored table honest about the shape it was meant to have.*

A table's declared shape is the standard. The shape check compares it with the stored table in both directions and reports every disagreement: a declared column that is missing, a stored column that is not declared, a column of a different kind, and a text column of a different width, whether narrower or wider. The check never fails by itself. It only reports.

Enforcement is separate and is something the application asks for. When it is asked for, any reported disagreement becomes a failure, and the full list of disagreements is attached to it. When the table carries a shape stamp, enforcement also compares that stamp with the stamp of the declared shape, unless the application says to look at columns only. Opening or creating a table never runs the check on its own, because it would add cost and surprise to every access, so a table behind its declared shape is handed back as it is until someone asks.

A shape stamp is written on the table's own place at the time the table is first created through the collection path. Tables created some other way may carry no stamp, and nothing demands that they do.

A stored table cannot change shape in place. When its shape must change, the way to do it today is for the application to read every record under the old shape, create a new table under the new shape beside it, write each record into the new one, remove the old table, put the new one in its place, and stamp it. Nothing in the domain carries this out, and one version of it, removing the old table before the new one is safely in place, can lose the table if it fails halfway.

**Intended: the deliberate, opt-in shape rewrite.** Changing the stored shape of an existing table is a deliberate requirement of the customer or developer, never something that happens silently during an ordinary read or write of data. A rewrite is triggered only when both of two conditions hold: the operation is given the explicit shape-overwrite permission, and the presented shape actually differs from the stored table's shape. If the permission is not given, the stored table is left as it is, whatever drift exists. If the permission is given but the shapes agree, nothing is rewritten.

A rewrite is a change, so it belongs only to an archive opened for writing. **Intended:** a rewrite asked for on an archive opened for reading only is refused as an archive failure, and the stored table is left as it is.

When a rewrite is triggered, it runs on the write path only, because reads never rewrite, and it is crash-safe. It stages a new table with the declared shape beside the stored one. It copies every existing record into the new table, filling any added column from its default. It keeps the original table as a backup until the copy has been verified for matching records and for its storage settings, such as compression and indexes. Only then does it swap the new table into the original's place, stamp it, and remove the backup. If anything fails before the swap, the original table is still there.

Additive changes, such as adding a declared column or widening a text column, proceed under the shape-overwrite permission alone. Lossy changes, such as narrowing a text column, dropping a stored column that is no longer declared, or changing a column's kind, are refused unless the operation also explicitly permits destructive changes.

**Agnostic or variable:** agnostic. The disagreements the check can find, the rule that enforcing is opt-in, and the intended rule that a rewrite happens only by explicit permission are the same for every table. The shapes themselves are the application's.

### 5.8 Absence: stand-ins and stored names

*Letting a left-out value come back the way it went in, where the archive allows.*

An archive cannot store "no value" in a text column or in an attribute. For an optional text, the domain agrees on one stand-in: the empty text. A field that is declared as optional is stored as the empty text when it has no value, and a stored empty text is read back as no value. A field that is not declared as optional is stored the same way but comes back as an empty text, not as no value. When a record collection or place facts are described in the application's own terms, the no-value is preserved right up to the moment of storage and restored right after reading.

Numbers and yes or no values have no such rule today. A left-out number is stored as zero and a left-out yes or no is stored as no, and they are read back as those values, indistinguishable from a recorded zero or no.

**Intended: declared optionality for every kind of column.** Any column, whether text, a whole number, a decimal number, or a yes or no, may be declared optional. A column declared optional carries a presence indicator beside its value. When a record leaves that column unrecorded, the presence indicator records the absence, and the value is read back as no value. When a value was recorded, it is read back as itself, even if it is empty text, zero, or no. A column not declared optional always holds a value. This replaces today's boundary, under which only optional text has an absence stand-in and numbers and yes or no values cannot tell an unrecorded value from a recorded one.

A fact or a column can be known to the archive by a short stored name and to the application by a longer working name. Either name is accepted when reading it back. Declarations of optional fields always use the working name.

When a stored record or a set of place facts lacks a field entirely, the field is not invented. The field's own default stands. Today, when a left-out value is written, it is stored as its absence stand-in even when the column declares a default of its own, so the declared default does not stand. **Intended:** a left-out value in a column that is not declared optional is stored as the column's declared default when it has one, and the intended shape rewrite fills an added column from that same default (5.7).

**Agnostic or variable:** agnostic. The stand-ins, and the intended presence indicator, are fixed by the domain. Which fields or columns are optional is the application's choice.

### 5.9 Indexes: speeding up conditions

*Making large tables answerable by condition.*

An index can be created on one column of a table, fully sorted. Once an index exists, no other step is needed to make use of it: every condition on that column, whether in a read, a stream, or a removal, uses it automatically. Whether a column has an index can be asked. Creating an index on a column that does not exist, or one that is already indexed, is a failure.

An index goes stale as records are added. Bringing it up to date is always something the application does explicitly, for one column or for every indexed column of the table. Asking to refresh a column that was never indexed is a failure, not a quiet no-op, because a quiet no-op would hide a mistaken assumption. An index is not refreshed by adding records or by saving, because that would add cost to every write whether or not the table has an index.

**Agnostic or variable:** variable along the economy axis. Whether to index, and which columns, is the application's choice. How an index behaves is the same for every table.

### 5.10 Economy: compression and compaction

*Trading processing time for space, deliberately.*

Nothing is compressed unless asked. Compression is a choice made when a table or an array is created. It pays for itself on large, long-lived, rarely rewritten data and does not on small or short-lived data.

Removing records never returns space. Compaction rewrites the whole archive with only what is alive, and its cost grows with the size of the archive, not with the amount removed. It keeps every index, and it keeps each place's existing compression unless a new compression choice is given, in which case that choice is applied during the same pass. After compaction the archive is open again in the same mode, so an application can carry on at once. Today, when the archive was opened for writing fresh, reopening it in that same mode discards what compaction has just written. **Intended:** compaction never discards the archive, whatever mode it was opened in. A failure of the copy or of the replacement is reported as a failure of compaction.

**Agnostic or variable:** variable along the economy axis. What to compress and when to compact is the application's choice. The mechanics are the same.

### 5.11 Safety: multi-read, single-write, and honest failures

*Making sure the archive is shared safely and never fails quietly.*

The archive access model is **multi-read, single-write**: multiple concurrent readers may inspect an archive at the same time, while at most one writer may modify it at a time, and no reader shares the archive with that writer. Today the domain provides no locking of its own, and the surrounding platform's locking is unreliable on some systems, notably network file systems, so an application that needs several writers must make one writer the owner of the archive and have the others go through it. **Intended: reads open the archive for reading only.** A read of records or of place facts, including the empty read of a missing archive or place, opens the archive for reading only. It never takes a writer's place, so one reader never keeps another reader from inspecting the same archive, and it leaves promptly when the read is done rather than holding the archive for longer than the read needs. Today some reads open the archive as if to write, which keeps other readers away and works against the multi-read part of the model.

**Intended: the archive-level writer guard.** The domain checks each attempt to open an archive for writing and refuses it cleanly, as a failure of the archive, when another writer already holds it, or when the archive is held for reading by a reader that the writer would overlap. Readers are likewise refused while a writer holds the archive. The guard holds whether the other holder is another running program or another part of the same program. A compaction keeps the writer's hold throughout, including while the archive is closed and reopened, so that no other writer can step in between. The guard keeps the multi-read, single-write model enforced by the domain, so an overlapping writer is refused rather than relying solely on the discipline of the host application.

**Intended: a conflict is reported as a conflict.** When an attempt to open an archive is refused because another holder would overlap it, the refusal is reported as an archive failure that says the archive is held by another writer or reader. Today such a conflict can be reported as a missing archive, or escape as a raw error from the storage beneath, so a conflict is mistaken for something else.

The domain has no concurrent form of its own: access is one operation after another, and an application that wants concurrency must keep every operation short and self-contained, and never hold one open archive across several tasks at once.

Every failure of the archive is reported as a failure of the archive, not as a failure of the application's own rules, with the original cause kept beside it. This is the rule the domain keeps, but today it is not kept everywhere. A missing attribute, an unknown column, a malformed condition, an access mode that cannot be carried out, a reader meeting a writer within the same program, and a value that cannot be recorded as an attribute can each escape as a raw error from the storage beneath, and a conflict with another holder can be reported as a missing archive. **Intended:** every failure of the archive, including each of these, is reported as a specific failure of the archive, consistently and in the same way, and nothing is misreported as a different failure. Failures are specific: the archive is absent, has the wrong name ending, is opened in an unknown mode, is already open, is not yet open, a place is missing, a group or table could not be created, a read or a condition could not be carried out, a write or a removal or the creation of an array failed, a shape disagrees, an index could not be made or refreshed, or compaction failed. **Intended:** the list also names an attribute that is missing, a place of the wrong kind, an attribute value of the wrong kind, and an archive held by another writer or reader. A failure that has nothing to do with the archive is never relabeled as one.

**Agnostic or variable:** agnostic.

### 5.12 Missing archives: the empty read and the strict read

*Giving "nothing here yet" one meaning where it is expected, and a loud meaning where it is not.*

When an application reads a collection of records from an archive that does not exist yet, the answer is empty: nothing for a single record, an empty list for many, no records for a stream, and no for an existence question. The same holds for place facts: nothing found, and no. None of these reads create the archive. Where the archive exists but the table or place within it does not, the answer is the same empty one.

Opening an archive directly for reading or for reading with changes, when it does not exist, is a failure. A missing archive is a normal empty read for something that was never written, and it is an error for a caller that expected the archive to be there. An application that wants to survive a missing archive asks whether it exists first, and never opens in the adding mode just to read, because that mode would create it.

Writing, removing records, and checking a shape all open the archive and may create it. Removing from a missing archive is not an empty read.

**Agnostic or variable:** agnostic. The two stances are fixed by the domain.

## 6. How the behaviors compose

The behaviors form one path from placing to keeping, with checking and safety alongside:

```mermaid
flowchart LR
    P[Open the archive] --> G[Place data at an address]
    G --> S[Declare its shape]
    S --> R[Record facts and records]
    R --> F[Read by address, range, or condition]
    S --> C[Check the shape]
    F --> I[Index the busy columns]
    R --> K[Compress and compact]
```

- **Place and declare.** The archive is opened, groups are created, and each table is created from a declared shape. A group may itself be the home of a typed record.
- **Record.** Facts are set on places, records are added to tables, group-backed records are written as the facts of their groups, and arrays are written with numbers, file bytes, or long text. Absent values are given their stand-ins.
- **Read.** Records and facts are read whole, by range, by condition, or as a stream. A missing archive reads as empty.
- **Keep.** Indexes are created and refreshed, compression is chosen at creation, and the archive is compacted when removal has left space unused.
- **Alongside.** Shape checks can be run at any time, and every failure is reported as one of the archive.

Two compositions matter most. A place with its own facts and its child records composes place facts on a group with a record collection in a table beneath it, so one concept is stored across both and found through one path. When that concept is one typed record, the same composition is a group-backed record, and an array beneath the group may hold its long text or file bytes. A shape check composes the declared shape with the stored table and, when present, the shape stamp, and returns either nothing to report or a list of disagreements.

## 7. Relationships and cross-boundary rules

### 7.1 Containment

An archive holds a tree of places. A group holds places, and may itself be one group-backed record. A table holds table records, and a table record holds one value for each of the table's columns. An array holds one sequence: numbers, the byte contents of a file, or long text. Any place may carry any number of attributes. A table carries its shape stamp as one of its own attributes. A concept that needs both its own facts and a collection of child records keeps the facts on a group and the records in a table beneath it. The two are separate pieces of storage, found by the same path and by a path beneath it.

### 7.2 What attaches to a place

Title, attributes, shape stamp, indexes, compression, and the records or sequence it holds all attach to the place itself. A shape stamp attaches to the table, not to its parent group. This is deliberate: a group may hold several tables, each with its own shape, and a stamp on the group would mix their versions together and collide with the group's own unrelated facts. Whatever is true for a place at one depth is true at any depth.

### 7.3 Rules that keep references honest

- A place named by a path must exist before it is read, or be created together with the thing placed there. Enclosing groups are created along with a new place.
- A fact may be set or read only on a place that exists.
- A table record may be written only with the columns its table has.
- An index may be created only on a column the table has, and only once.
- An index may be refreshed only if it was created.
- A shape check compares a declared shape with a stored table that exists.
- An archive opened directly for reading must exist. An archive opened for writing must have an existing folder to live in.

### 7.4 What does not cross a boundary

Where the archive file physically sits and which software reads it is not this domain's concern. The meaning of the values in a table is not this domain's concern. Which application may open the archive, and in which mode, is decided outside. The shapes the application declares belong to the application and are only checked here. The multi-read, single-write model is stated here and, today, has to be kept by the application; the intended writer guard brings its enforcement into the domain.

## 8. The agnostic core and the variable edge

### 8.1 Built once

- Addressing: the path, the creation of enclosing groups, and the existence question.
- Typing: the column kinds, and the return of ordinary values from stored ones.
- Absence: the stand-ins and the restoration of no value for declared optional text, and, as intended, the presence indicator for any column declared optional.
- Checking: what counts as shape drift, the shape stamp, and the rule that enforcing is opt-in.
- Changing: the intended deliberate, opt-in shape rewrite, with its rule that it runs only under explicit permission and only when the shapes differ.
- The empty read and the strict read for missing archives.
- Indexing rules, compression choice at creation, and compaction.
- The multi-read, single-write access model, the intended writer guard, and the honest reporting of failure.

### 8.2 Varies per application

- The layout of groups and paths.
- Whether each kind of typed record is kept as table records or as group-backed records.
- The columns, kinds, and text widths of each table, and the stored and working names of each fact.
- Which fields and columns are optional.
- Whether an operation is permitted to overwrite a stored table's shape, and whether it may make destructive changes.
- Which columns are indexed, which data is compressed, and when the archive is compacted.
- How an application arranges, today, to keep to multi-read, single-write.

### 8.3 Entanglements, honestly stated

- **No way to change a table record in place, today.** A table record can be added or removed, and nothing else. A change is a removal and an addition, which moves the record to the end. Where order matters, this matters. Editing matching records in place, preserving their order, is intended (5.4). A group-backed record is changed by setting its facts again, but today it cannot be removed as a whole (5.4).
- **No way to remove or change a place, today.** Records can be removed from a table, but a group, a table, an array, or an attribute cannot be removed, and an array cannot be changed once created. The only ways to drop a whole table are the manual shape change in 5.7 and a rewrite of the archive. Removal and mutation across every kind of place and attribute are intended (5.2, 5.5, and 5.6).
- **Absence means different things by kind, today.** An optional text can come back as no value. A left-out number comes back as zero and a left-out yes or no comes back as no, and these cannot be told apart from real values. An application that needs to know whether a number was recorded has to keep that fact itself. Declaring any column optional, with a presence indicator, is intended (5.8).
- **A shape cannot move, today.** A table is fixed at creation. Changing its shape today is a manual, many-step rewrite that every application writes for itself, and one version of it, removing the old table before the new one is safely in place, can lose the table if it fails halfway. The deliberate, opt-in, crash-safe shape rewrite is intended (5.7): it runs only when the explicit shape-overwrite permission is given and the shapes actually differ, and it refuses lossy changes unless destructive changes are explicitly permitted.
- **The shape check is optional, so drift can sit unseen.** A table behind its declared shape is returned as it is. The stamp is written only when a table is created through the collection path, and a stale stamp with matching columns is a different matter from a column that has drifted.
- **Two ways to describe a shape.** An application can describe a table's columns as a plain description, or declare them in the form that actually creates the table. Only the second one is acted on. The first is informational, and nothing keeps the two in step.
- **Text widths are part of the shape.** Widening a text column is a shape change like any other, and a stored width that is wider than declared is drift too, not a harmless surplus.
- **Space is not returned by removal.** Only compaction returns it, and compaction costs in proportion to the whole archive.
- **Indexes go stale quietly.** Adding records does not refresh an index. The application must do it, and nothing reminds it to.
- **Compression is fixed at creation.** A stored table keeps its compression until a compaction is asked to change it. Plain arrays cannot be compressed at all, so asking for compression changes the kind of storage that is used.
- **Some failures are not reported as failures of the archive, today.** A few problems, such as a missing attribute, an unknown column, a malformed condition, an access mode that cannot be carried out, or a conflict with another holder, can escape as raw errors from the storage beneath or be reported as a different failure. Reporting every one of them as a specific archive failure is intended (5.11).
- **Some opening and closing rules are not fully kept, today.** The mode that writes fresh only if none exists is named but not carried out, and a close can leave the archive held when saving pending writes fails. Carrying out every mode and always releasing on close are intended (5.1).
- **A lookup does not check the kind of place, today.** Asking for a table at the path of a group hands back the group. Checking the kind of place on lookup is intended (5.2).
- **Attributes are not held to their kinds, and a cleared fact can linger, today.** An attribute can be given a value beyond text, a number, or a yes or no, and clearing a field of place facts can leave its old stored value behind. Holding attributes to their kinds, and removing the stored attribute of a cleared field, are intended (5.6).
- **A declared default does not always stand, today.** A left-out value is stored as its absence stand-in even when its column declares a default. Letting the declared default stand is intended (5.8).
- **Compaction can discard an archive, today.** When the archive was opened for writing fresh, compaction reopens it in that mode and discards what it just wrote. Compaction that never discards the archive is intended (5.10).
- **Reads can take a writer's place, today.** Some reads open the archive as if to write, which keeps other readers from inspecting it at the same time. Reads that open the archive for reading only are intended (5.11).
- **No concurrent writing, and no guard today.** Multi-read, single-write is the access model, but today it is kept by the application and by the platform, and this domain offers no locking of its own. The evidence for how the rule behaves comes from one family of operating systems. An archive-level writer guard that refuses an overlapping writer, and reports the conflict as a conflict, is intended (5.11).
- **No concurrent form.** The domain offers only one-operation-after-another access. Offering a concurrent form would invite the very overlap that corrupts an archive.
- **Collections and facts do not combine.** One concept that needs both a record collection and place facts keeps them as two separate pieces over the same archive. They cannot be one thing, even when the group is itself a group-backed record and the pieces beneath it are its parts.
- **The archive name ending matters only for reading.** Reading requires a recognized ending. Writing does not check it.

## 9. Boundaries

### 9.1 Inside the domain

- Archives, their opening modes, and their closing.
- Places: groups, tables, and arrays, with paths and titles.
- Columns, column kinds, and declared shapes.
- Records: table records and group-backed records, as the situation calls for; adding, reading by all, range, condition, and stream, and removing by condition, with in-place editing of matching records as intended; and writing and reading group-backed records as the facts of their groups and the places beneath them.
- Arrays: sequences of numbers, the byte contents of files, and variable-length long text.
- Attributes and place facts.
- Shape checks, shape drift, enforcement, and shape stamps, with the deliberate, opt-in shape rewrite as intended.
- Removing and mutating groups, tables, arrays, and attributes, as intended.
- Absence stand-ins and stored names, with per-column declared optionality and the presence indicator as intended.
- The multi-read, single-write access model, with the archive-level writer guard as intended.
- Indexes, compression, and compaction.
- The empty read and the strict read for missing archives.
- Honest failure reporting, with every failure reported as a specific failure of the archive as intended.
- Checking the kind of place on lookup, carrying out every opening mode, releasing the archive on every close, holding attributes to their kinds, and compaction that never discards the archive, all as intended.

### 9.2 Outside the domain

- **What the data means** - owned by the application that uses the archive.
- **Rules between records, such as uniqueness or relations** - owned by the application that uses the archive.
- **Several writers at once** - refused; today the application must arrange a single owner for the archive, and the intended writer guard refuses an overlapping writer from within the domain.
- **A general engine for moving data from one shape to another** - not part of the domain. The intended shape rewrite only brings a stored table onto the shape the application declares for it, and only when explicitly permitted.
- **Showing, publishing, or transmitting data** - owned by the application that uses the archive.
- **Where the archive physically lives and how it is made available to readers** - owned by the platform it runs on.

## 10. Where this leads

The directions that have been settled are marked **intended** where they are described: the deliberate, opt-in shape rewrite, refused on an archive opened for reading only (5.7); removing and mutating every kind of place and attribute, together with in-place editing of records (5.2, 5.4, 5.5, and 5.6); declared optionality with a presence indicator for every kind of column (5.8); and the multi-read, single-write access model, with reads that open the archive for reading only and an archive-level writer guard that reports a conflict as a conflict (5.11). Alongside them, the rules that are stated but not yet fully kept are marked **intended**: every opening mode carried out and every close releasing the archive (5.1), checking the kind of place on lookup (5.2), every stream resolving when asked (5.4), attributes held to their kinds and cleared facts removed (5.6), a declared default standing for a left-out value (5.8), compaction that never discards the archive (5.10), and honest, consistent failures everywhere (5.11). The items below remain directions the analysis implies and are candidates for their own proposals. None of them is agreed.

1. **One way to describe a shape** - reconciling the plain description and the declared form so that only one has to be stated (8.3).
2. **Rewriting very large tables** - changing a shape or compression for tables too large to hold at once, including how the intended shape rewrite copies a table that cannot be held at once (5.7 and 5.10).
