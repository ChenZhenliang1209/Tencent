# -*- coding: utf-8 -*-

import os
import json
import types
import logging
from tencentcloud.common import credential
from tencentcloud.common.profile.client_profile import ClientProfile
from tencentcloud.common.profile.http_profile import HttpProfile
from tencentcloud.common.exception.tencent_cloud_sdk_exception import TencentCloudSDKException
from tencentcloud.teo.v20220901 import teo_client, models as teo_models
from tencentcloud.vpc.v20170312 import vpc_client, models as vpc_models

log_file = "./eo_whitelist.log"

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def get_current_eo_white_list(zone_id, ip_type="ipv4"):
    """
    获取当前版本的白名单ip
    参数:
        zone_id(str): eo的站点id
        ip_type(str,可选): 可选值为 "ipv4", "ipv6", "all"，默认为 "ipv4"
    返回:
        list: 指定类型的IP地址列表，或包含两种类型的字典
    """
    try:
        # 实例化一个teo http选项，可选的，没有特殊需求可以跳过
        teo_httpProfile = HttpProfile()
        teo_httpProfile.endpoint = "teo.tencentcloudapi.com"
        # 实例化一个teo client选项，可选的，没有特殊需求可以跳过
        teo_clientProfile = ClientProfile()
        teo_clientProfile.httpProfile = teo_httpProfile
        # 实例化要请求产品的client对象,clientProfile是可选的
        client = teo_client.TeoClient(cred, "", teo_clientProfile)
        # 实例化一个请求对象,每个接口都会对应一个request对象
        req = teo_models.DescribeOriginACLRequest()
        params = {
            "ZoneId": zone_id
        }
        req.from_json_string(json.dumps(params))
        # 返回的resp是一个DescribeOriginACLResponse的实例，与请求对象对应
        resp = client.DescribeOriginACL(req)
        resp_json = json.loads(resp.to_json_string())
        origin_acl_info = resp_json.get("OriginACLInfo", {})
        current_acl = origin_acl_info.get("CurrentOriginACL", {})
        entire_addresses = current_acl.get("EntireAddresses", {})       
        ipv4_list = entire_addresses.get("IPv4", [])
        ipv6_list = entire_addresses.get("IPv6", [])
        if ip_type.lower() == "ipv4":
            return ipv4_list
        elif ip_type.lower() == "ipv6":
            return ipv6_list
        else:
            return {
                "ipv4":ipv4_list,
                "ipv6":ipv6_list
            }
    except TencentCloudSDKException as err:
        logger.error(f"获取EdgeOne白名单IP失败: {str(err)}")
        return False


def get_next_eo_white_list(zone_id, ip_type="ipv4"):
    """
    获取下一个版本的白名单ip
    参数:
        zone_id(str): eo的站点id
        ip_type(str,可选): 可选值为 "ipv4", "ipv6", "all"，默认为 "ipv4"
    返回:
        list: 指定类型的IP地址列表，或包含两种类型的字典
    """
    try:
        # 实例化一个teo http选项，可选的，没有特殊需求可以跳过
        teo_httpProfile = HttpProfile()
        teo_httpProfile.endpoint = "teo.tencentcloudapi.com"
        # 实例化一个teo client选项，可选的，没有特殊需求可以跳过
        teo_clientProfile = ClientProfile()
        teo_clientProfile.httpProfile = teo_httpProfile
        # 实例化要请求产品的client对象,clientProfile是可选的
        client = teo_client.TeoClient(cred, "", teo_clientProfile)
        # 实例化一个请求对象,每个接口都会对应一个request对象
        req = teo_models.DescribeOriginACLRequest()
        params = {
            "ZoneId": zone_id
        }
        req.from_json_string(json.dumps(params))
        # 返回的resp是一个DescribeOriginACLResponse的实例，与请求对象对应
        resp = client.DescribeOriginACL(req)
        resp_json = json.loads(resp.to_json_string())
        origin_acl_info = resp_json.get("OriginACLInfo", {})
        next_acl = origin_acl_info.get("NextOriginACL", {})
        if next_acl != None:
            entire_addresses = next_acl.get("EntireAddresses", {})       
            ipv4_list = entire_addresses.get("IPv4", [])
            ipv6_list = entire_addresses.get("IPv6", [])
            if ip_type.lower() == "ipv4":
                return ipv4_list

            elif ip_type.lower() == "ipv6":
                return ipv6_list

            else:
                return {
                    "ipv4":ipv4_list,
                    "ipv6":ipv6_list
                }
        else:
            return False
    except TencentCloudSDKException as err:
        logger.error(f"获取EdgeOne白名单IP失败: {str(err)}")
        return False


def update_whitelist_to_sg(ipm_id, ips):
    """
    更新白名单ip到安全组的参数模版
    参数：
        ipm_id(str): 安全组参数模版id
        ips(list): ip地址,一般由函数get_next_eo_white_list返回
    返回：
        执行成功返回True
    """
    try:
        # 实例化一个vpc http选项，可选的，没有特殊需求可以跳过
        vpc_httpProfile = HttpProfile()
        vpc_httpProfile.endpoint = "vpc.tencentcloudapi.com"
        # 实例化一个vpc client选项，可选的，没有特殊需求可以跳过
        vpc_clientProfile = ClientProfile()
        vpc_clientProfile.httpProfile = vpc_httpProfile
        # 实例化要请求产品的client对象,clientProfile是可选的
        client = vpc_client.VpcClient(cred, "ap-shanghai", vpc_clientProfile)
        # 实例化一个请求对象,每个接口都会对应一个request对象
        req = vpc_models.ModifyAddressTemplateAttributeRequest()
        params = {
            "AddressTemplateId": ipm_id,
            "Addresses": ips
        }
        req.from_json_string(json.dumps(params))
        # 请求接口更新安全组参数模版IP地址
        client.ModifyAddressTemplateAttribute(req)
        return True
    except TencentCloudSDKException as err:
        logger.error(f"更新EdgeOne白名单IP失败: {str(err)}")
        return False


def confirm_eo_whitelist_update(zone_id):
    """
    确认EO白名单ip已更新
    参数：
        zone_id(str): eo的站点id
    返回：
        执行成功返回True，执行失败返回False
    """
    try:
        # 实例化一个http选项，可选的，没有特殊需求可以跳过
        teo_httpProfile = HttpProfile()
        teo_httpProfile.endpoint = "teo.tencentcloudapi.com"
        # 实例化一个client选项，可选的，没有特殊需求可以跳过
        teo_clientProfile = ClientProfile()
        teo_clientProfile.httpProfile = teo_httpProfile
        # 实例化要请求产品的client对象,clientProfile是可选的
        client = teo_client.TeoClient(cred, "", teo_clientProfile)
        # 实例化一个请求对象,每个接口都会对应一个request对象
        req = teo_models.ConfirmOriginACLUpdateRequest()
        params = {
            "ZoneId": zone_id
        }
        req.from_json_string(json.dumps(params))
        # 请求接口确认EO白名单ip已更新
        client.ConfirmOriginACLUpdate(req)
        return True
    except TencentCloudSDKException as err:
        logger.error(f"确认更新EdgeOne白名单IP失败: {str(err)}")
        return False
    

def main(zone_id, ipm_id): 
    """
    主函数，检查EO白名单是否有更新，有则更新无则返回
    参数：
        zone_id(str): eo的站点id
        ipm_id(str): 安全组参数模版id
    """
    logging.info("开始检查EdgeOne白名单更新...")
    #获取最新eo白名单ip
    ips = get_next_eo_white_list(zone_id)
    #如果get_next_eo_white_list函数返回空，代表回源IP为最新，无需更新
    if not ips:
        logger.info("EdgeOne白名单无更新，无需操作...")
        return
    #如果get_next_eo_white_list函数返回不为空，就执行回源IP更新
    logging.info("检查到EdgeOne白名单有更新，开始更新...")
    if update_whitelist_to_sg(ipm_id, ips[:100]):
        #如果回源IP源站更新成功，则通知EO确认已更新
        # confirm_eo_whitelist_update(zone_id)
        logger.info("EdgeOne白名单更新完成...")
        logger.info("当前白名单ip如下：")
        for ip in get_current_eo_white_list(zone_id):
            logger.info(ip)
    else:
        logger.info("EdgeOne白名单更新失败...")


if __name__ == "__main__":
    # zone_id = "zone-2jn6ehw3ugk2"
    zone_id = "zone-xxx"
    ipm_id = "ipm-xxx"
    # 实例化一个认证对象，入参需要传入腾讯云账户 SecretId 和 SecretKey，此处还需注意密钥对的保密
    cred = credential.Credential(os.getenv("TENCENTCLOUD_SECRET_ID"), os.getenv("TENCENTCLOUD_SECRET_KEY"))
    # 使用临时密钥示例
    # cred = credential.Credential("SecretId", "SecretKey", "Token")
    try:
        main(zone_id, ipm_id)
    except Exception as err:
        logger.error(f"脚本执行过程中发生致命错误: {str(err)}")

