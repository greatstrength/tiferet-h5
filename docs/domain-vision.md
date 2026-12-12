# Domain Vision Statement - Tiferet H5

**Status:** Draft - **Domain:** Hierarchical Data Archives
**Companion:** docs/core-domain-distillation.md

## The bet: data kept as one navigable archive, not as a scatter of files

Most applications that keep structured data end up with a file for every concern. A catalog's labels live in one place, its items in another, its measurements in a third, and each has its own layout and its own idea of what "missing" means. Time passes. A column is added and the older files quietly disagree with what the application expects. Rows are deleted and the file stays just as large. A file that is not there yet is an error in one place and an empty answer in another. Nobody can say whether a file still has the shape the application believes it has.

The H5 domain takes the opposite bet. Everything the application keeps lives in one archive, laid out as a tree of named places. Every place has an address. A place can hold a few small facts about itself, a table of typed records, or an array of numbers, file bytes, or long text, and it can hold other places beneath it. A typed record may also be kept as a group of its own, with its facts on the group and its longer or nested parts beneath it, when that serves it better than a row in a table. The shape of every table is declared once, stated in terms people can read, and can be checked against what is actually stored. The archive is made for large, long-lived, typed data, and it is read the way scientists and analysts read it: by address, by range, by condition, and in a steady stream when it is too big to hold at once.

## What this domain makes real

**The archive is a place where typed data lives at an address, is written once and read many ways, and stays honest about its own shape.** It holds groups of places, tables of typed records, arrays of numbers, file bytes, and long text, and small named facts attached to any place. It reads whole tables, ranges of records, or only the records that meet a condition, and it can hand records back one at a time. It can speed up a condition with an index, shrink data with compression, and give back unused space by compaction. It can say whether a table still has the shape that was declared for it. It treats a missing archive, a missing place, and an empty table as three different things, and says so plainly. Today it can add records and remove them, and set facts on a place, but it cannot yet remove a place or a fact, change an array, or edit records where they stand; doing all of these is intended.

## What we get for it

### Data that has an address

Every place in the archive is reached by a path such as /features/calc/steps. A group of places, the facts about it, and the tables beneath it are all found the same way, so what is true of finding one is true of finding any. It is intended that asking for a group, a table, or an array also checks what kind of place is at that address, and refuses when the place there is of another kind.

### Records that stay typed

A table declares its columns once: each has a name and a kind, such as text of a fixed width, a whole number, a decimal number, or a yes or no. Records written to it are held to those kinds, and records read from it come back as ordinary values, not as storage artifacts. A typed record is not always best kept as a row. When a record carries its own facts alongside parts that are variable in length, optional, or nested, it may instead be kept as a group of its own, with its fields as the group's facts and those parts as places beneath it. Long text is one such part: kept in an array beneath the group, it is stored at its own length and does not force needless padding into a fixed-width column across every row of a table, including the rows of records that never use that field, even though space for the column would otherwise be allocated for every row.

### Reading only what is needed

A reader can take every record, a range of records, or the records that meet a condition. A very large table can be read one record at a time without being held in memory all at once. A condition on a column can be backed by an index when the table is large enough to need one.

### Shapes that can be checked

The declared shape of a table can be compared with the stored table in both directions: columns that are missing, columns that should not be there, kinds that disagree, and text widths that disagree. A table can carry a stamp of the shape it was created with, so a reader can tell cheaply whether it is behind. Checking is something the reader asks for. Nothing is quietly changed.

### One meaning for absence

An archive that has not been created yet, a place that does not exist, and a table with no records are different situations. Reading a collection from an archive that is not there yet gives an empty answer. Asking a specific place for something that should be there is a failure. A value that is left out should come back the way it went in. Today only an optional text does so, through one agreed stand-in, while a left-out number or yes or no comes back as zero or no. It is intended that any column may be declared optional and carry a presence indicator, so that an unrecorded value of any kind comes back as absent. It is also intended that a left-out value in a column that declares a default of its own is stored as that default.

### Archives that stay compact

Compression is chosen when a table or an array is created. Deleting records leaves the archive as large as it was, so compaction rewrites it with only what is alive, and may change compression in the same pass. Today compaction can discard the archive when it was opened for writing fresh. It is intended that compaction never discards the archive, whatever mode it was opened in.

### Failures that say what happened

Every failure of the archive is reported as a failure of the archive, with the original cause kept beside it. A problem with the data is never mistaken for a problem with the application's own rules, and a problem is never swallowed. Today some problems, such as a missing fact, an unknown column, a malformed condition, an access mode that cannot be carried out, or a conflict with another holder, can escape as raw errors from the storage beneath, and a conflict can be reported as a missing archive. It is intended that every problem of the archive is reported as a specific failure of the archive, consistently, and that nothing is misreported as a different failure.

## The core of the work

Everything the archive does follows one path:

> **Place** the data at an address -> **declare its shape** -> **record** it -> **read** it back by address, range, or condition -> **keep** it compact and honest.

One idea holds the rest together: the path is the unit of address. Facts, tables, arrays, shape stamps, and indexes all attach to a place, so what is true for one place is true for every place at every depth. What varies from application to application is the layout of the places and the shape of the records kept in them. What varies from reader to reader is how much is read and by which condition. The addressing, the typing, the checking, and the keeping are built once and work the same way everywhere.

## What it deliberately does not do

It does not decide what the data means. A table holds records and a place holds facts, but which records matter, what a price or a title is, and how one record relates to another belong to the application that uses the archive. It follows a multi-read, single-write access model: several readers may inspect one archive at the same time, but it does not let several writers share one archive at the same moment. One writer at a time is the only safe way to write, and the domain says so and does not hide it. Today the application keeps this rule, and some reads open the archive as if to write, which keeps other readers away. It is intended that every read opens the archive for reading only, that an archive-level guard refuses an overlapping writer, and that such a conflict is reported as a conflict. It does not change a table's shape in place, because a stored table is fixed when it is created, and it does not carry a general-purpose engine for moving data from one shape to another. It never reshapes a stored table silently: it is intended that a stored table is rewritten onto a new shape only when a customer or developer deliberately permits it and the shapes actually differ, and then only in a crash-safe way. It does not present data on screen, send it across a network, or decide where an archive physically lives. Its job is to keep typed, hierarchical data findable, checkable, and compact, and to do that job reliably for everything built on top of it.
