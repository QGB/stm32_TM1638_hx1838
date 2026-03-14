import os, subprocess, sys

target_dir = 'C:/test/stm32_pc13/';os.makedirs(target_dir, exist_ok=True)
gcc_path = r'C:\Users\qgb\AppData\Local\Arduino15\packages\STMicroelectronics\tools\xpack-arm-none-eabi-gcc\13.2.1-1.1\bin\\'
cmsis_core_path = r'C:\Users\qgb\AppData\Local\Arduino15\packages\STMicroelectronics\tools\CMSIS\5.9.0\CMSIS\Core\Include'
stm32_include = r'C:\Users\qgb\AppData\Local\Arduino15\packages\STMicroelectronics\hardware\stm32\2.8.0\system\Drivers\STM32F1xx_HAL_Driver\Inc'
device_include = r'C:\Users\qgb\AppData\Local\Arduino15\packages\STMicroelectronics\hardware\stm32\2.8.0\system\Drivers\CMSIS\Device\ST\STM32F1xx\Include'

code = '''c
#include "stm32f1xx.h"
void delay_ms(uint32_t ms){for(uint32_t i=0;i<ms*8000;i++)__asm("nop");}
int main(void){
    RCC->APB2ENR|=RCC_APB2ENR_IOPCEN;
    GPIOC->CRH&=~(GPIO_CRH_MODE13|GPIO_CRH_CNF13);
    GPIOC->CRH|=GPIO_CRH_MODE13_0;
    while(1){GPIOC->ODR^=GPIO_ODR_ODR13;delay_ms(500);}
}
'''

linker_script = '''
MEMORY
{
    FLASH (rx) : ORIGIN = 0x08000000, LENGTH = 64K
    RAM (xrw) : ORIGIN = 0x20000000, LENGTH = 20K
}
SECTIONS
{
    .isr_vector : { *(.isr_vector) } >FLASH
    .text : { *(.text*) } >FLASH
    .rodata : { *(.rodata*) } >FLASH
    .data : { *(.data*) } >RAM AT>FLASH
    .bss : { *(.bss*) } >RAM
    _end = .;
}
'''

with open(target_dir+'main.c', 'w', encoding='utf-8') as f: f.write(code[2:])  # 写入C代码
with open(target_dir+'stm32f103c8t6.ld', 'w', encoding='utf-8') as f: f.write(linker_script)  # 写入链接脚本

cmds = [
    f'"{gcc_path}arm-none-eabi-gcc" -mcpu=cortex-m3 -mthumb -I"{cmsis_core_path}" -I"{stm32_include}" -I"{device_include}" -DSTM32F103xB -c main.c -o main.o',
    f'"{gcc_path}arm-none-eabi-gcc" -mcpu=cortex-m3 -mthumb -T stm32f103c8t6.ld -nostartfiles -Wl,-Map=output.map main.o -o output.elf',
    f'"{gcc_path}arm-none-eabi-objcopy" -O ihex output.elf output.hex'
]
for i, cmd in enumerate(cmds):
    print(f'执行命令: {cmd}')
    result = subprocess.run(cmd, shell=True, cwd=target_dir, capture_output=True, text=True)
    if result.returncode != 0:
        print(f'第{i+1}步失败:', result.stderr)
        sys.exit(1)
print('编译完成，hex文件位于', target_dir+'output.hex')