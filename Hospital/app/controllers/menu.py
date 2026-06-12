from tornado.web import authenticated
from controllers.base import BaseHandler
from models.menu import MenuModel

class MenuHandler(BaseHandler):
    @authenticated
    def get(self, menu_id=None):
        if menu_id:
            menu = MenuModel.get_by_id(menu_id)
            if menu:
                self.write_json({"code": 0, "data": menu.to_dict()})
            else:
                self.write_json({"code": -1, "message": "菜单不存在"}, 404)
        else:
            menus = MenuModel.get_tree()
            self.write_json({"code": 0, "data": menus})
    
    @authenticated
    def post(self):
        data = self.request.body.decode("utf-8")
        import json
        data = json.loads(data)
        name = data.get("name")
        path = data.get("path")
        parent_id = data.get("parent_id", 0)
        
        if not name:
            self.write_json({"code": -1, "message": "菜单名称必填"}, 400)
            return
        
        menu = MenuModel.create(name, path, parent_id, data.get("icon", ""), data.get("sort", 0))
        self.write_json({"code": 0, "message": "创建成功", "data": menu.to_dict()})
    
    @authenticated
    def put(self, menu_id):
        data = self.request.body.decode("utf-8")
        import json
        data = json.loads(data)
        if MenuModel.update(menu_id, **data):
            menu = MenuModel.get_by_id(menu_id)
            self.write_json({"code": 0, "message": "更新成功", "data": menu.to_dict()})
        else:
            self.write_json({"code": -1, "message": "更新失败"}, 500)
    
    @authenticated
    def delete(self, menu_id):
        if MenuModel.delete(menu_id):
            self.write_json({"code": 0, "message": "删除成功"})
        else:
            self.write_json({"code": -1, "message": "删除失败"}, 500)
