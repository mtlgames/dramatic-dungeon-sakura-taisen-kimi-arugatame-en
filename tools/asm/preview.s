@ Word puzzle, the line that shows what was tapped so far. tools/gfx_lips.py holds the bytes.
@ loop: in place of the call of the frame routine; notes the set (r6) and goes there.
@ preview(r0 window, r1 format): in place of text(window, format, tapped characters): the English word instead.
@ bl placeholders: 0x1000 order of the taps, 0x2000 word(set, order), 0x3000 string slot, 0x4000 text
loop:
ldr r1,[pc,#84]         @ NOTE, the first word after the code
str r6,[r1]
ldr r1,[pc,#84]         @ FRAME, the second
bx r1
preview:
push {r4,r5,r6,lr}
sub sp,#32
adds r4,r0,#0
adds r5,r1,#0
add r0,sp,#0
movs r1,#0
movs r2,#32
clear:
subs r2,#4
str r1,[r0,r2]
bne clear
bl #0x1000
ldr r0,[pc,#52]         @ NOTE
ldr r0,[r0]
add r1,sp,#0
bl #0x2000
movs r0,#0
bl #0x3000
add r6,sp,#0
scan:
ldmia r6!,{r1}
cmp r1,#1               @ the end tile was tapped: the word keeps its ! or ?
beq show
cmp r1,#0
bne scan
adds r2,r0,#0
end:
ldrb r1,[r2]
adds r2,#1
cmp r1,#0
bne end
subs r2,#2
strb r1,[r2]
show:
adds r2,r0,#0
adds r0,r4,#0
adds r1,r5,#0
bl #0x4000
add sp,#32
pop {r4,r5,r6,pc}
