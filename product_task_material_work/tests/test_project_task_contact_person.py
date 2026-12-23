# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo.tests.common import TransactionCase


class TestProjectTaskContactPerson(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.project = cls.env["project.project"].create({"name": "Proyecto de prueba"})

    def test_task_without_contact_person(self):
        task = self.env["project.task"].create(
            {"name": "Tarea sin contacto", "project_id": self.project.id}
        )
        self.assertFalse(task.contact_person)

    def test_contact_person_is_stored_and_read(self):
        task = self.env["project.task"].create(
            {
                "name": "Tarea con contacto",
                "project_id": self.project.id,
                "contact_person": "Ana Pérez",
            }
        )
        task.invalidate_recordset()
        self.assertEqual(task.contact_person, "Ana Pérez")
        task.write({"contact_person": "Luis Gómez"})
        task.invalidate_recordset()
        self.assertEqual(task.contact_person, "Luis Gómez")
