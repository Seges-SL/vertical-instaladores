# product_task_material_work: fallo al instalar con datos de demo

Rama: `17.0-fix-demo-stock-picking-type` (sale de `17.0`). Estado: arreglo aplicado,
**pendiente de probar y fusionar en 17.0**.

## Problema

`product_task_material_work` no se instala en una base de datos con datos de demo, y
por eso no se pueden crear las BD de tests (`odoo-dev 17 tests <modulo>`) de ningún
módulo que dependa de él.

`sale.order._compute_stock_options` (`models/sale_order.py`) hacía:

```python
picking_type = self.env.ref('product_task_material_work.stock_picking_type_task_material')
```

Al instalar el módulo, el ORM recalcula ese campo almacenado sobre los pedidos de demo
de `sale` antes de cargar `data/stock_picking_type_data.xml`, que va después en
`data`. El XML ID todavía no existe y la instalación aborta con
`ValueError: External ID not found in the system: product_task_material_work.stock_picking_type_task_material`.

En una BD sin demo, como producción, no se nota: no hay pedidos que recalcular en ese
momento.

### Cómo reproducirlo

Desde un repo cliente que dependa del vertical (por ejemplo REFRIMAR, con la rama
`17.0` del vertical):

```
odoo-dev 17 arrancar
odoo-dev 17 tests product_task_material_work
```

La BD de tests nueva falla al instalar `product_task_material_work` con el error de
arriba.

## Arreglo aplicado (una línea)

```diff
-            picking_type = self.env.ref('product_task_material_work.stock_picking_type_task_material')
+            picking_type = self.env.ref('product_task_material_work.stock_picking_type_task_material', raise_if_not_found=False) or self.env['stock.picking.type']
```

Si el registro aún no existe, `picking_type` es un recordset vacío: `.id` y
`.default_location_*_id` dan `False` y el pedido queda sin tipo de operación ni
ubicaciones por defecto, salvo que haya valores en `ir.default`. Con el registro
cargado, el comportamiento es el mismo que antes.

Comprobado en local (2026-11-16) con REFRIMAR: con el arreglo, la BD de tests de
`refrimar_sale_line_percent` se crea y sus tests se ejecutan.

## Observación (no corregida aquí)

`_compute_stock_options` asigna el tipo de operación "Task material" de la compañía
principal a pedidos de cualquier compañía. En multicompañía, o en tests que crean su
propia compañía (`TestSaleCommon`), eso da `Incompatible companies on records`
(`picking_type_id` y `location_id`). Los tests de REFRIMAR lo esquivan por su cuenta.
Si algún cliente es multicompañía, conviene buscar el tipo de operación por compañía.

## Pendiente

1. Probarlo:
   - `odoo-dev 17 tests product_task_material_work` debe crear la BD y ejecutar sus tests;
   - `odoo-dev 17 actualizar product_task_material_work` sobre una copia de cliente
     no debe cambiar nada en los pedidos existentes.
2. Fusionar la rama en `17.0` y actualizar `product_task_material_work` en los VPS que
   lo usen. Es un cambio sin efecto con los datos ya cargados.
3. Decidir si se aborda la observación multicompañía (otra rama).
