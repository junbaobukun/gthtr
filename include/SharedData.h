#pragma once

#ifdef __cplusplus
extern "C" {
#endif

// 定义全局数组（C链接）
extern double zer[50000];  // 50000个元素的全局数组
extern int zei[50000]; 

#define liq   10   // zedi温度数组起始位置
#define lil   3
#define lig   6

#define lrq   20   // zedr热流密度数组起始位置
#define lrl   20
#define lrg   3
#define lrgx  8

#ifdef __cplusplus
}
#endif