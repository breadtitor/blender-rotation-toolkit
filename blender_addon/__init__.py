"""Optional Blender UI adapter for the dependency-free rotation_toolkit package.

Install the Python package into Blender's Python environment, then install this
folder as an add-on. The math core remains independently testable outside Blender.
"""

bl_info = {
    "name": "Rotation Conversion Toolkit",
    "author": "Qiaoxi Guo",
    "version": (1, 0, 0),
    "blender": (4, 0, 0),
    "location": "View3D > Sidebar > Rotation",
    "description": "Convert the selected object's rotation representation without changing orientation",
    "category": "Object",
}

try:
    import bpy
except ImportError:  # Allows static analysis outside Blender.
    bpy = None


if bpy is not None:
    class ROTATION_OT_convert_to_quaternion(bpy.types.Operator):
        bl_idname = "rotation.convert_to_quaternion"
        bl_label = "Use Quaternion"
        bl_options = {"REGISTER", "UNDO"}

        def execute(self, context):
            active = context.active_object
            if active is None:
                self.report({"ERROR"}, "Select an object first.")
                return {"CANCELLED"}
            orientation = active.rotation_euler.to_quaternion()
            active.rotation_mode = "QUATERNION"
            active.rotation_quaternion = orientation
            return {"FINISHED"}


    class ROTATION_OT_convert_to_euler(bpy.types.Operator):
        bl_idname = "rotation.convert_to_euler"
        bl_label = "Use XYZ Euler"
        bl_options = {"REGISTER", "UNDO"}

        def execute(self, context):
            active = context.active_object
            if active is None:
                self.report({"ERROR"}, "Select an object first.")
                return {"CANCELLED"}
            orientation = active.rotation_quaternion.copy()
            active.rotation_mode = "XYZ"
            active.rotation_euler = orientation.to_euler("XYZ")
            return {"FINISHED"}


    class ROTATION_PT_tools(bpy.types.Panel):
        bl_label = "Rotation Toolkit"
        bl_idname = "ROTATION_PT_tools"
        bl_space_type = "VIEW_3D"
        bl_region_type = "UI"
        bl_category = "Rotation"

        def draw(self, _context):
            column = self.layout.column(align=True)
            column.operator("rotation.convert_to_quaternion")
            column.operator("rotation.convert_to_euler")
            column.label(text="Orientation is preserved")


    _CLASSES = (ROTATION_OT_convert_to_quaternion, ROTATION_OT_convert_to_euler, ROTATION_PT_tools)


    def register():
        for item in _CLASSES:
            bpy.utils.register_class(item)


    def unregister():
        for item in reversed(_CLASSES):
            bpy.utils.unregister_class(item)
else:
    def register():
        raise RuntimeError("This add-on must be registered inside Blender.")


    def unregister():
        return None
