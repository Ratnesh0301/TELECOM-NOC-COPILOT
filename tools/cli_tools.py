class CLITool:

    COMMANDS = {

        "BGP":
        [
            "show ip bgp summary",
            "show ip route",
            "clear ip bgp *"
        ],

        "INTERFACE":
        [
            "show interfaces",
            "show inventory",
            "shut",
            "no shut"
        ],

        "LINUX":
        [
            "journalctl -xe",
            "systemctl status",
            "netstat -tulpn"
        ]
    }

    def get_commands(
        self,
        category: str
    ):

        return self.COMMANDS.get(
            category,
            []
        )