#!/bin/sh


tabX_enter() {
    for i in $(seq 1 $1)
    do
        ydotool key 15:1 15:0
        sleep 0.01
    done

    ydotool key 28:1 28:0
    sleep 0.01
}

make_magic() {
    tabX_enter 3
    sleep 0.5

    tabX_enter 3
    sleep 0.1

    for i in $(seq 1 9); do
        tabX_enter 5
    done

    tabX_enter 4
    sleep 0.1

    tabX_enter 3
    sleep 0.1
}

make_magicN(){
    #ydotool mousemove --absolute -x 225 -y 190
    #sleep 1

    for i in $(seq 1 $1); do
        echo Make $i/$1
        make_magic
        #ydotool mousemove -x 0 -y 13
        sleep 2
    done
}

ydotool key 56:1 15:1 15:0 56:0
sleep 0.1

if [ -n "$1" ]; then
    make_magicN $1
else
    make_magic
fi
