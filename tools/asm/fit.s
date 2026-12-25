@ fit(r4 menu window) -> r2 = its x. Called when draw(w) is about to create the window's text layer: a window narrower
@ than its longest line grows to it (whole tiles) and moves left if it would leave the screen. A line with a line break
@ is not measured (the width gate holds it). tools/engine.py holds the bytes. bl 0x1000 = CELLS (drawn width / 6, up).
push {r4,r5,r6,r7,lr}
sub sp,#8
ldr r0,[r4,#4]          @ text layer, -1 = not made yet
adds r0,#1
bne done
ldr r5,[r4,#0x30]       @ items, 0x2D8 bytes each
movs r0,#0xa
ldrsb r6,[r4,r0]        @ how many
movs r0,#0x18
ldrsh r0,[r4,r0]
str r0,[sp]             @ widest so far
items:
subs r6,#1
bmi grown
movs r0,#0
ldrsb r7,[r5,r0]        @ texts of this item
texts:
subs r7,#1
bmi next
lsls r1,r7,#2
adds r1,r5,r1
str r1,[sp,#4]
ldr r0,[r1,#0x20]
adds r1,r0,#0
scan:
ldrb r2,[r1]
adds r1,#1
cmp r2,#0xa
beq texts
cmp r2,#0
bne scan
bl #0x1000
lsls r1,r0,#1
adds r0,r0,r1
lsls r0,r0,#1           @ up to 5 px more than drawn: such a window grows one tile it could do without
ldr r1,[sp,#4]
ldrh r1,[r1,#8]         @ x of the text in the window
adds r0,r0,r1
ldr r1,[sp]
cmp r0,r1
ble texts
str r0,[sp]
b texts
next:
movs r0,#0xb6
lsls r0,r0,#2
adds r5,r5,r0
b items
grown:
ldr r0,[sp]
movs r1,#0x18
ldrsh r1,[r4,r1]
cmp r0,r1
ble done
adds r0,#7
lsrs r0,r0,#3
lsls r0,r0,#3
strh r0,[r4,#0x18]
movs r1,#0x14
ldrsh r1,[r4,r1]
adds r1,r1,r0
movs r2,#248
subs r2,r2,r1
bpl done
ldrh r1,[r4,#0x14]
adds r1,r1,r2
strh r1,[r4,#0x14]
done:
movs r0,#0x14
ldrsh r2,[r4,r0]
add sp,#8
pop {r4,r5,r6,r7,pc}
