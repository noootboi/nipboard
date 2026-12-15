/*                      52 KEY POSITIONS (binding order in nipboard.keymap)

  ╭───────────────────────────╮                         ╭───────────────────────────╮
  │  0   1   2   3   4   5    │                         │    6   7   8   9  10  11  │
  │ 12  13  14  15  16  17    │                         │   18  19  20  21  22  23  │
  │ 24  25  26  27  28  29    │                         │   30  31  32  33  34  35  │
  ╰──────────────╮  36  37    │ 50 (enc)       (enc) 51 │    38  39  ╭──────────────╯
     5-way  43                                                         48  5-way
         40 42 44                                                   45 47 49
            41                                                         46

  ╭───────────────────────────╮                         ╭───────────────────────────╮
  │ LT5 LT4 LT3 LT2 LT1 LT0   │                         │   RT0 RT1 RT2 RT3 RT4 RT5 │
  │ LM5 LM4 LM3 LM2 LM1 LM0   │                         │   RM0 RM1 RM2 RM3 RM4 RM5 │
  │ LB5 LB4 LB3 LB2 LB1 LB0   │                         │   RB0 RB1 RB2 RB3 RB4 RB5 │
  ╰──────────────╮  LH1 LH0   │ LEC               REC   │   RH0 RH1  ╭──────────────╯
  5-way: LJ_LEFT LJ_DOWN LJ_PRESS LJ_UP LJ_RIGHT   /   RJ_LEFT RJ_DOWN RJ_PRESS RJ_UP RJ_RIGHT

  LT/LM/LB/RT/RM/RB: top, middle (home) and bottom rows; 0 = index column,
  5 = outer column. LH1/RH1 = outer thumb keys, LH0/RH0 = inner thumb keys.
*/

#pragma once

#define LT5  0  // left top row
#define LT4  1
#define LT3  2
#define LT2  3
#define LT1  4
#define LT0  5

#define RT0  6  // right top row
#define RT1  7
#define RT2  8
#define RT3  9
#define RT4 10
#define RT5 11

#define LM5 12  // left middle (home) row
#define LM4 13
#define LM3 14
#define LM2 15
#define LM1 16
#define LM0 17

#define RM0 18  // right middle (home) row
#define RM1 19
#define RM2 20
#define RM3 21
#define RM4 22
#define RM5 23

#define LB5 24  // left bottom row
#define LB4 25
#define LB3 26
#define LB2 27
#define LB1 28
#define LB0 29

#define RB0 30  // right bottom row
#define RB1 31
#define RB2 32
#define RB3 33
#define RB4 34
#define RB5 35

#define LH1 36  // left outer thumb
#define LH0 37  // left inner thumb
#define RH0 38  // right inner thumb
#define RH1 39  // right outer thumb

#define LJ_LEFT  40  // left 5-way switch
#define LJ_DOWN  41
#define LJ_PRESS 42
#define LJ_UP    43
#define LJ_RIGHT 44

#define RJ_LEFT  45  // right 5-way switch
#define RJ_DOWN  46
#define RJ_PRESS 47
#define RJ_UP    48
#define RJ_RIGHT 49

#define LEC 50  // left encoder push switch
#define REC 51  // right encoder push switch
