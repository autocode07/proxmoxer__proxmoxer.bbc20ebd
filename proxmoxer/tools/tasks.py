import time


import time


class Tasks:
    """
    Ease-of-use tools for interacting with the tasks endpoints
    in the Proxmox API.
    """

    @staticmethod
    def blocking_status(prox, task_id, timeout=300, polling_interval=0.01):
        """
        Turns getting the status of a Proxmox task into a blocking call
        by polling the API until the task completes

        :param prox: The Proxmox object used to query for status
        :type prox: ProxmoxAPI
        :param task_id: the UPID of the task
        :type task_id: str
        :param timeout: If the task does not complete in this time (in seconds) return None, defaults to 300
        :type timeout: int, optional
        :param polling_interval: the time to wait between checking for status updates, defaults to 0.01
        :type polling_interval: float, optional
        :return: the status of the task
        :rtype: dict
        """
        start_time = time.time()
        
        while True:
            # Check if timeout has been exceeded
            if time.time() - start_time > timeout:
                return None
            
            try:
                # Get the task status from Proxmox API
                # Decode UPID to get node information
                upid_info = Tasks.decode_upid(task_id)
                node = upid_info['node']
                
                # Query the task status
                status = prox.nodes(node).tasks(task_id).status.get()
                
                # Check if task is completed (status field exists and is not 'running')
                if 'status' in status and status['status'] != 'running':
                    return status
                    
            except Exception:
                # If there's an error querying, continue polling
                pass
            
            # Wait before next poll
            time.sleep(polling_interval)

    @staticmethod
    def decode_upid(upid):
        """
        Decodes the sections of a UPID into separate fields

        :param upid: a UPID string
        :type upid: str
        :return: The decoded information from the UPID
        :rtype: dict
        """
        # UPID format: UPID:node:pid:starttime:type:id:user@realm:status
        parts = upid.split(':')
        
        if len(parts) < 8 or parts[0] != 'UPID':
            raise ValueError("Invalid UPID format")
        
        return {
            'upid': upid,
            'node': parts[1],
            'pid': int(parts[2]),
            'starttime': int(parts[3]),
            'type': parts[4],
            'id': parts[5],
            'user': parts[6],
            'status': parts[7] if len(parts) > 7 else None
        }

    @staticmethod
    def decode_log(log_list):
        """
        Takes in a task's log data and returns a multiline string representation

        :param log_list: The log formatting returned by the Proxmox API
        :type log_list: list of dicts
        :return: a multiline string of the log
        :rtype: str
        """
        if not log_list:
            return ""
        
        log_lines = []
        for log_entry in log_list:
            # Each log entry typically has 'n' (line number) and 't' (text) fields
            if isinstance(log_entry, dict):
                if 't' in log_entry:
                    log_lines.append(log_entry['t'])
                elif 'text' in log_entry:
                    log_lines.append(log_entry['text'])
                else:
                    # If it's a dict but doesn't have expected keys, convert to string
                    log_lines.append(str(log_entry))
            else:
                # If it's not a dict, convert to string
                log_lines.append(str(log_entry))
        
        return '\n'.join(log_lines)
