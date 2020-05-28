import json
from graphqlclient import GraphQLClient
from config import smashgg_API, smashgg_API_version

def create_client():
# This function is just to initialize a graphQL client.
    client = GraphQLClient('https://api.smash.gg/gql/' + smashgg_API_version)
    client.inject_token('Bearer ' + smashgg_API)
    return client

def totalNumPages(phaseId):
    total = create_client().execute('''
        query GetTotalPages($phaseId: ID!){
            phase(id: $phaseId){
                seeds(query: {perPage: 100}){
                    pageInfo {
                        totalPages
                    }
                }
            }
        }''',
        {
            "phaseId": phaseId
        }
    )
    total = json.loads(total)
    if 'errors' in total:
        return print(f"Error: {total['errors']}")
    else:
        return int(total["data"]["phase"]["seeds"]["pageInfo"]["totalPages"])

def findSeeds(phaseId, page):
# This function is for grabbing the initial seeded list of teams and players for manipulation.
    data = create_client().execute('''
        query GetPhaseSeeds($phaseId: ID!, $page: Int!) {
            phase(id: $phaseId) {
                seeds(query: {page: $page, perPage: 100})
                    {
                    nodes {
                        id
                        seedNum
                        entrant {
                            name
                            participants {
                                gamerTag
                                connectedAccounts
                                }
                            }
                        }
                    }
                }
            }''',
        {
            "phaseId": phaseId,
            "page": page
        }
    )
    seeds = json.loads(data)
    if 'errors' in seeds:
        return print(f"Error: {seeds['errors']}")
    else:
        return seeds["data"]["phase"]["seeds"]["nodes"]

def plantSeeds(phaseId, seeds):
# This function will upload the new seeds directly to smash.gg
# The seeds list must be exactly "seeds[seedId: ID!, seedNum: ID!, phaseGroupId: ID]"
    status = create_client().execute('''
        mutation UpdatePhaseSeeding ($phaseId: ID!, $seedMapping: [UpdatePhaseSeedInfo]!) {
            updatePhaseSeeding(phaseId: $phaseId, seedMapping: $seedMapping) {
                id
            }
        }''',
        {
            "phaseId": phaseId,
            "seedMapping": seeds
        }
    )
    errorCheck = json.loads(status)
    if 'errors' in errorCheck:
        print(f"Error: {errorCheck['errors']}")
        success = False
        return success
    else:
        success = True
        return success