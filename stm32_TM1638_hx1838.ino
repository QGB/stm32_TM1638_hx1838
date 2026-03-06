#include <Arduino.h>
#include <TM1638plus.h> 
#include <IRremote.hpp> 

#define TM1638_STB_PIN  PA4   
#define TM1638_CLK_PIN  PA5   
#define TM1638_DIO_PIN  PA6   
#define IR_RECEIVE_PIN  PA2  // 确保不要和 TM1638 冲突

TM1638plus tm(TM1638_STB_PIN, TM1638_CLK_PIN, TM1638_DIO_PIN, true);

// 状态变量
unsigned long lastLedTime = 0;
bool ledState = false;
uint8_t digits[8] = {0}; 

const uint8_t digitToSegment[] = {
  0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07, 
  0x7F, 0x6F, 0x77, 0x7C, 0x39, 0x5E, 0x79, 0x71  
};

void updateDisplay() {
  for (uint8_t i = 0; i < 8; i++) {
    tm.display7Seg(i, digitToSegment[digits[i]]);
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(PC13, OUTPUT);
  
  tm.displayBegin();
  tm.brightness(4); // 降低点亮度，稳定供电
  
  // 修正：禁用 ENABLE_LED_FEEDBACK，防止红外库抢夺 PC13 控制权
  IrReceiver.begin(IR_RECEIVE_PIN, DISABLE_LED_FEEDBACK); 
  
  updateDisplay();
}

void loop() {
  unsigned long currentMillis = millis();

  // 1. 独立的心跳逻辑 (每500ms翻转一次)
  if (currentMillis - lastLedTime >= 500) {
    lastLedTime = currentMillis;
    ledState = !ledState;
    digitalWrite(PC13, ledState ? LOW : HIGH); 
  }

  // 2. 物理按键处理 (仅在按下时修改 digits)
  static uint32_t lastKeyCheck = 0;
  if (currentMillis - lastKeyCheck > 150) {
    uint8_t buttons = tm.readButtons();
    if (buttons) {
      for (uint8_t i = 0; i < 8; i++) {
        if (buttons & (1 << i)) {
          digits[i] = (digits[i] + 1) % 16; // 支持显示 A-F
          tm.setLED(i, true);
        } else {
          tm.setLED(i, false);
        }
      }
      updateDisplay();
      lastKeyCheck = currentMillis;
    }
  }

  // 3. 红外接收逻辑
  if (IrReceiver.decode()) {
    // 关键修正：使用 command (通常是 2 位十六进制) 或 decodedRawData
    // 如果是 NEC 协议，decodedRawData 通常是 32 位，command 是 8 位
    uint32_t irCode = IrReceiver.decodedIRData.decodedRawData;
    
    if (irCode > 0) { // 过滤掉 0 码（重复码）
        Serial.print("IR Code: 0x");
        Serial.println(irCode, HEX);

        // 将 32 位数据拆解到 8 个数码管上，持续保留
        for (int i = 0; i < 8; i++) {
          digits[i] = (irCode >> (i * 4)) & 0x0F; // 从低位到高位排列
        }
        updateDisplay();
    }
    
    IrReceiver.resume(); 
  }
}
