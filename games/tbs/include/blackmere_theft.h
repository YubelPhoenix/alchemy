#ifndef BLACKMERE_THEFT_H
#define BLACKMERE_THEFT_H
/* Shared by native scene and host arithmetic checks. */
static inline int BlackmereTheftAmount(int purse) { return purse<=0?0:purse<50?purse:50; }
static inline int BlackmereTheftCanRefund(int purse,int amount) {
 return amount>=0 && amount<=50 && purse>=0 && purse<=999999-amount;
}
#endif
