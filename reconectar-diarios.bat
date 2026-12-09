@echo off
net use Z: /delete /y >nul 2>&1
net use \\almacen.crm\diarios /delete /y >nul 2>&1
cmdkey /delete:almacen.crm >nul 2>&1
echo Credenciales limpias. Ingresa la clave nueva:
net use Z: \\almacen.crm\diarios /user:almacen.crm\diarios /savecred
pause
