@ tags(r0 text layer, r1 item, r2 x, r3 slots): the row of Kotodama tags in the item window. tools/engine.py holds the bytes.
@ The game's loop used the name's length both as slots and as width; here slots come from SIZES, the width from the text.
@ bl targets are placeholders: 1000 id of tag n, 2000 its name, 3000 CELLS, 4000 set position, 5000 coloured block, 6000 print
push {r4,r5,r6,r7,lr}
sub sp,#20
adds r4,r0,#0
adds r5,r1,#0
adds r6,r2,#0
adds r7,r3,#0
movs r0,#0
str r0,[sp]             @ n
str r0,[sp,#4]          @ block colour, 0 and 2 by turns
loop:
cmp r7,#0
ble end
ldr r1,[sp]
adds r0,r1,#1
str r0,[sp]
adds r0,r5,#0
bl #0x1000
cmp r0,#0
beq empty
ldr r1,[pc,#108]        @ SIZES
ldrb r1,[r1,r0]
subs r7,r7,r1
bl #0x2000
str r0,[sp,#8]
bl #0x3000
adds r0,#1
lsrs r0,r0,#1
b have
empty:
subs r7,#1
ldr r1,[pc,#88]         @ BLANK
str r1,[sp,#8]
movs r0,#1
have:
str r0,[sp,#12]         @ width in 12 px units
movs r1,#12
muls r1,r0,r1
adds r1,r1,r6
cmp r1,#220
bgt end
str r1,[sp,#16]
adds r0,r4,#0
adds r1,r6,#0
movs r2,#16
bl #0x4000
adds r0,r4,#0
ldr r1,[sp,#4]
ldr r2,[sp,#12]
bl #0x5000
adds r0,r4,#0
adds r1,r6,#0
movs r2,#16
bl #0x4000
adds r0,r4,#0
ldr r1,[pc,#40]         @ FORMAT
ldr r2,[sp,#8]
bl #0x6000
ldr r1,[pc,#28]         @ BLANK
ldr r0,[sp,#8]
cmp r0,r1
beq keep
ldr r0,[sp,#4]
movs r1,#2
subs r0,r1,r0
str r0,[sp,#4]
keep:
ldr r6,[sp,#16]
b loop
end:
add sp,#20
pop {r4,r5,r6,r7,pc}
nop
@ .word SIZES, BLANK, FORMAT
